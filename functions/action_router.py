import logging
import os
import re

import graph

CONFIDENCE_THRESHOLD = float(os.environ.get("CONFIDENCE_THRESHOLD", "0.7"))
PROTECTED_LOCALPARTS = {
    p.strip().lower()
    for p in os.environ.get("PROTECTED_LOCALPARTS", "admin,breakglass").split(",")
    if p.strip()
}
PRIVILEGED_GROUPS = {
    g.strip().lower()
    for g in os.environ.get("PRIVILEGED_GROUPS", "IT-Admins").split(",")
    if g.strip()
}
# Resource keywords the model may return, mapped to groups the router is allowed to check.
RESOURCE_GROUPS = {"finance": "Finance"}

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")

NO_IDENTITY_ACTIONS = {"escalate_human", "no_action", "send_kb_article"}
IDENTITY_ACTIONS = {"account_lookup", "group_membership_check", "password_reset_flag", "mfa_reset_flag"}


def _result(requested, executed, status, reason, details=None):
    return {
        "requested_action": requested,
        "executed_action": executed,
        "status": status,
        "reason": reason,
        "details": details or {},
    }


def _escalate(requested, reason, details=None):
    return _result(requested, "escalate_human", "escalated", reason, details)


def route_action(requester_email, triage):
    """Never raises: any failure falls back to human escalation."""
    requested = triage.get("recommended_action")
    try:
        return _route(requester_email, triage, requested)
    except Exception:
        logging.exception("Action routing failed")
        return _escalate(requested, "Routing error, failing closed to a human")


def _route(email, triage, requested):
    if requested not in NO_IDENTITY_ACTIONS | IDENTITY_ACTIONS:
        return _escalate(requested, "Unknown action, failing closed to a human")
    if triage.get("source") == "content_filter":
        return _escalate(requested, "Blocked by the platform content filter")

    if requested == "escalate_human":
        return _result(requested, "escalate_human", "escalated", "Triage recommended human review")
    if requested == "no_action":
        return _result(requested, "no_action", "completed", "No action required")
    if requested == "send_kb_article":
        return _result(requested, "send_kb_article", "completed_mock", "KB article suggestion queued (not implemented)")

    # Everything below acts on an identity, so gate it hard.
    confidence = triage.get("confidence", 0)
    if confidence < CONFIDENCE_THRESHOLD:
        return _escalate(requested, f"Confidence {confidence} is below threshold {CONFIDENCE_THRESHOLD}")
    if not EMAIL_RE.match(email):
        return _escalate(requested, "Requester address is not a valid email")
    if email.split("@")[0].lower() in PROTECTED_LOCALPARTS:
        return _escalate(requested, "Protected account, no automation allowed")

    user = graph.get_user(email)
    if user is None:
        return _escalate(requested, "Requester not found in the directory")
    if not user.get("accountEnabled"):
        return _escalate(requested, "Requester account is disabled")

    groups = graph.get_user_groups(user["id"])
    if {g.lower() for g in groups} & PRIVILEGED_GROUPS:
        return _escalate(requested, "Privileged account (member of a privileged group), no automation allowed")

    summary = {
        "display_name": user.get("displayName"),
        "department": user.get("department"),
        "job_title": user.get("jobTitle"),
        "groups": groups,
    }

    if requested == "account_lookup":
        return _result(requested, requested, "completed", "Account verified", summary)

    if requested == "group_membership_check":
        resource = (triage.get("requested_resource") or "").lower()
        group = next((g for key, g in RESOURCE_GROUPS.items() if key in resource), None)
        if group is None:
            return _escalate(requested, "Requested resource is not mapped to a managed group", summary)
        is_member = group.lower() in {g.lower() for g in groups}
        reason = "Already a member of the group" if is_member else "Not a member, access request needs approval"
        return _result(requested, requested, "completed", reason, {"group": group, "is_member": is_member})

    # password_reset_flag / mfa_reset_flag: mocked on purpose, records intent only.
    return _result(
        requested,
        requested,
        "completed_mock",
        "Intent recorded, no change made (mock)",
        {"intent": requested, "target": user.get("userPrincipalName")},
    )