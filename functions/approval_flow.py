"""Decide a pending approval and, if approved, perform the MFA reset. The only code allowed to
call okta.reset_factors.

Order of events on approve:
  1. approvals.decide()  - single use, not expired, approver is not the requester
  2. gates re-checked NOW (Entra user enabled, not privileged, not protected; Okta account is
     the same one that was approved and is still ACTIVE) - request-time checks are not trusted
  3. okta.reset_factors() exactly once, never retried
  4. outcome recorded (approval row, audit events, dashboard summary row)

Returns (http_status, body). Bodies carry stable codes and short reasons only.
"""
import logging

import action_router
import approvals
import graph
import okta
from audit import AuditTrail

# Approval-phase audit events are numbered after the intake events (001..00N).
AUDIT_START = 100
MAX_APPROVER = 100


def _recheck(row):
    """Return None if every gate still passes, else a short reason."""
    requester = row["requester"]
    if requester.split("@")[0].lower() in action_router.PROTECTED_LOCALPARTS:
        return "Protected account, no automation allowed"

    user = graph.get_user(requester)
    if user is None:
        return "Requester no longer found in the directory"
    if not user.get("accountEnabled"):
        return "Requester account is now disabled"
    groups = graph.get_user_groups(user["id"])
    if {g.lower() for g in groups} & action_router.PRIVILEGED_GROUPS:
        return "Requester is now in a privileged group, no automation allowed"

    current = okta.get_user(row["target_login"])
    if current["id"] != row["okta_user_id"]:
        return "Okta account no longer matches the one that was approved"
    if current.get("status") != "ACTIVE":
        return f"Okta account is now {current.get('status')}, not ACTIVE"
    return None


def _is_requester(ticket_id, approver_oid):
    """True if the verified approver is the same Entra user as the requester.

    The approvals table compares names; this compares directory object IDs, so an alias or
    differently written address cannot be used to approve your own request. Runs BEFORE the
    approval is claimed, so a refused self-approval does not use up the single-use approval.
    """
    row = approvals.get(ticket_id)
    if row is None:
        return False  # decide() will answer not_found
    user = graph.get_user(row["requester"])
    return bool(user) and str(user.get("id", "")).lower() == approver_oid


def process_decision(ticket_id, approver, decision, approver_oid=None):
    if decision not in ("approve", "deny"):
        return 400, {"error": "decision must be 'approve' or 'deny'"}
    approver = (approver or "").strip() if isinstance(approver, str) else ""
    if not approver or len(approver) > MAX_APPROVER:
        return 400, {"error": f"approver is required (1-{MAX_APPROVER} characters)"}

    approve = decision == "approve"
    audit = AuditTrail(ticket_id, start=AUDIT_START)

    if approver_oid:
        try:
            same_person = _is_requester(ticket_id, approver_oid)
        except Exception:
            logging.exception("Could not compare approver and requester for ticket %s", ticket_id)
            return 503, {"error": "approver_check_unavailable"}
        if same_person:
            audit.event("approval_refused", {"approver": approver, "code": "self_approval"})
            return 403, {"error": "self_approval", "message": "The requester cannot approve their own request"}

    try:
        row = approvals.decide(ticket_id, approver, approve)
    except approvals.NotFound:
        return 404, {"error": "not_found"}
    except approvals.SelfApproval:
        audit.event("approval_refused", {"approver": approver, "code": "self_approval"})
        return 403, {"error": "self_approval", "message": "The requester cannot approve their own request"}
    except approvals.AlreadyDecided:
        return 409, {"error": "already_decided"}
    except approvals.Expired:
        audit.event("approval_expired", {})
        audit.update_summary({"status": "escalated", "executed_action": "escalate_human",
                              "reason": "MFA reset approval expired, needs a human"})
        return 410, {"error": "expired"}
    except approvals.Conflict:
        return 409, {"error": "conflict"}
    except approvals.ApprovalError as e:
        return 400, {"error": e.code}
    except Exception:
        logging.exception("Approval store failure for ticket %s", ticket_id)
        return 503, {"error": "approval_store_unavailable"}

    approver = row["approver"]  # normalised

    if not approve:
        audit.event("denied", {"approver": approver})
        audit.update_summary({"status": "escalated", "executed_action": "escalate_human",
                              "reason": f"MFA reset denied by {approver}, needs a human"})
        return 200, {"ticket_id": ticket_id, "status": "denied", "approver": approver}

    audit.event("approved", {"approver": approver, **({"approver_oid": approver_oid} if approver_oid else {})})
    return _execute(ticket_id, row, approver, audit)


def _finish(ticket_id, ok, reason, audit):
    try:
        approvals.finish(ticket_id, ok, reason)
    except Exception:
        # The reset (if any) already happened; never hide that, but do not crash on bookkeeping.
        logging.exception("Could not record the outcome for ticket %s", ticket_id)
        audit.event("finish_failed", {"ok": ok})


def _execute(ticket_id, row, approver, audit):
    try:
        blocked = _recheck(row)
        if blocked is None:
            okta.reset_factors(row["okta_user_id"])
    except Exception as e:
        logging.exception("MFA reset failed for ticket %s", ticket_id)
        reason = f"{type(e).__name__}: {e}"[:200] if isinstance(e, okta.OktaError) else f"Unexpected {type(e).__name__}"
        audit.event("execution_failed", {"approver": approver, "reason": reason})
        _finish(ticket_id, False, reason, audit)
        audit.update_summary({"status": "failed", "executed_action": "none",
                              "reason": f"MFA reset approved by {approver} but failed: {reason}"})
        return 502, {"ticket_id": ticket_id, "status": "failed", "reason": reason}

    if blocked is not None:
        audit.event("execution_blocked", {"approver": approver, "reason": blocked})
        _finish(ticket_id, False, blocked, audit)
        audit.update_summary({"status": "failed", "executed_action": "none",
                              "reason": f"MFA reset approved by {approver} but blocked: {blocked}"})
        return 409, {"ticket_id": ticket_id, "status": "blocked", "reason": blocked}

    audit.event("executed", {"approver": approver, "okta_user_id": row["okta_user_id"]})
    _finish(ticket_id, True, "MFA factors reset", audit)
    audit.update_summary({"status": "completed", "executed_action": "mfa_reset_flag",
                          "reason": f"MFA reset in Okta, approved by {approver}"})
    return 200, {"ticket_id": ticket_id, "status": "executed", "approver": approver,
                 "target": row["target_login"]}
