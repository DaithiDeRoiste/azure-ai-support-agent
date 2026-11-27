"""Approval records for privileged actions (table `approvals`, PK = ticket ID, RK = "approval").

Unlike audit writes these are NOT best effort: if a request cannot be recorded the caller
must fail closed (escalate to a human). State machine, enforced with ETag compare-and-swap:

    pending -> approved -> executed | failed
    pending -> denied
    pending -> expired   (a pending request past its expiry is never approvable)

`decide()` is the single-use gate: only one caller can move pending -> approved. If the
process dies after approval but before execution the row stays `approved` and is never
retried automatically, so a reset can happen at most once per approval.
"""
import os
from datetime import datetime, timedelta, timezone

from azure.core import MatchConditions
from azure.core.exceptions import (
    ResourceExistsError,
    ResourceModifiedError,
    ResourceNotFoundError,
)

import audit

TABLE = "approvals"
ROW_KEY = "approval"
TTL_HOURS = float(os.environ.get("APPROVAL_TTL_HOURS", "4"))

PENDING, APPROVED, DENIED, EXECUTED, FAILED, EXPIRED = (
    "pending", "approved", "denied", "executed", "failed", "expired",
)


class ApprovalError(Exception):
    """Base class. `code` is stable and safe to return to a caller."""
    code = "approval_error"


class NotFound(ApprovalError):
    code = "not_found"


class AlreadyExists(ApprovalError):
    code = "already_exists"


class Expired(ApprovalError):
    code = "expired"


class AlreadyDecided(ApprovalError):
    code = "already_decided"


class SelfApproval(ApprovalError):
    code = "self_approval"


class Conflict(ApprovalError):
    code = "conflict"


def _utcnow():
    return datetime.now(timezone.utc)


def _iso(dt):
    return dt.isoformat()


def _table():
    return audit._get_service().get_table_client(TABLE)


def _public(entity):
    return {k: v for k, v in dict(entity).items() if k not in ("PartitionKey", "RowKey")} | {
        "ticket_id": entity["PartitionKey"]
    }


def _is_expired(entity):
    return _utcnow() >= datetime.fromisoformat(entity["expires_utc"])


def request(ticket_id, requester, okta_user_id, target_login, action):
    """Record a pending approval. Raises AlreadyExists if the ticket already has one."""
    now = _utcnow()
    entity = {
        "PartitionKey": ticket_id,
        "RowKey": ROW_KEY,
        "requester": requester.strip().lower(),
        "okta_user_id": okta_user_id,
        "target_login": target_login,
        "action": action,
        "status": PENDING,
        "requested_utc": _iso(now),
        "expires_utc": _iso(now + timedelta(hours=TTL_HOURS)),
        "approver": "",
        "decided_utc": "",
        "result": "",
    }
    try:
        _table().create_entity(entity)
    except ResourceExistsError:
        raise AlreadyExists(f"Ticket {ticket_id} already has an approval request") from None
    return _public(entity)


def _load(ticket_id):
    try:
        return _table().get_entity(partition_key=ticket_id, row_key=ROW_KEY)
    except ResourceNotFoundError:
        raise NotFound(f"No approval request for ticket {ticket_id}") from None


def _swap(entity, **changes):
    """Update only if nobody changed the row since we read it."""
    patch = {"PartitionKey": entity["PartitionKey"], "RowKey": ROW_KEY, **changes}
    try:
        _table().update_entity(
            patch, mode="merge",
            etag=entity.metadata["etag"], match_condition=MatchConditions.IfNotModified,
        )
    except ResourceModifiedError:
        raise Conflict("The approval was changed by someone else") from None


def get(ticket_id):
    """Return the approval as a plain dict, or None."""
    try:
        return _public(_load(ticket_id))
    except NotFound:
        return None


def decide(ticket_id, approver, approve):
    """Move pending -> approved/denied exactly once. Returns the row as it was claimed.

    Raises NotFound, Expired, AlreadyDecided, SelfApproval or Conflict. The approver must be
    a different person from the requester.
    """
    approver_norm = (approver or "").strip().lower()
    if not approver_norm:
        raise ApprovalError("An approver name is required")
    entity = _load(ticket_id)

    if approver_norm == entity["requester"]:
        raise SelfApproval("The requester cannot approve their own request")
    if entity["status"] != PENDING:
        raise AlreadyDecided(f"Approval is already {entity['status']}")
    if _is_expired(entity):
        try:
            _swap(entity, status=EXPIRED)
        except Conflict:
            pass
        raise Expired("The approval request has expired")

    _swap(
        entity,
        status=APPROVED if approve else DENIED,
        approver=approver_norm,
        decided_utc=_iso(_utcnow()),
    )
    claimed = _public(entity)
    claimed["status"] = APPROVED if approve else DENIED
    claimed["approver"] = approver_norm
    return claimed


def finish(ticket_id, ok, result=""):
    """Record the outcome of an approved action: approved -> executed or failed."""
    entity = _load(ticket_id)
    if entity["status"] != APPROVED:
        raise AlreadyDecided(f"Cannot finish an approval that is {entity['status']}")
    _swap(entity, status=EXECUTED if ok else FAILED, result=str(result)[:500])
