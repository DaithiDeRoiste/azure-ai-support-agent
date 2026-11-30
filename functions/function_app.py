import json
import logging
import os
import re
import time
import uuid
from datetime import datetime, timezone

import azure.functions as func

import approval_flow
import entra_auth
from action_router import route_action
from audit import AuditTrail
from triage import triage_ticket

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)

MAX_SUBJECT = 200
MAX_DESCRIPTION = 4000
TICKET_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def _json(body, status=200):
    return func.HttpResponse(json.dumps(body, indent=2), status_code=status, mimetype="application/json")


@app.route(route="tickets", methods=["POST"])
def ingest_ticket(req: func.HttpRequest) -> func.HttpResponse:
    started = time.monotonic()

    try:
        payload = req.get_json()
    except ValueError:
        return _json({"error": "Body must be valid JSON"}, 400)

    if not isinstance(payload, dict):
        return _json({"error": "Body must be a JSON object"}, 400)

    for field in ("requester_email", "subject", "description"):
        value = payload.get(field)
        if not isinstance(value, str) or not value.strip():
            return _json({"error": f"Missing or empty field: {field}"}, 400)

    subject = payload["subject"].strip()
    description = payload["description"].strip()
    requester = payload["requester_email"].strip()
    if len(subject) > MAX_SUBJECT or len(description) > MAX_DESCRIPTION:
        return _json({"error": "Subject or description too long"}, 400)

    raw_id = payload.get("ticket_id")
    if raw_id is not None and not (isinstance(raw_id, str) and TICKET_ID_RE.match(raw_id)):
        return _json({"error": "ticket_id must be 1-64 characters: letters, digits, - or _"}, 400)

    ticket_id = raw_id or str(uuid.uuid4())
    received_at = datetime.now(timezone.utc).isoformat()

    audit = AuditTrail(ticket_id)
    # The description is deliberately not stored: it can contain personal data or pasted credentials.
    audit.event("received", {"requester_email": requester, "subject": subject, "description_length": len(description)})

    try:
        triage = triage_ticket(subject, description)
    except Exception as e:
        logging.exception("Triage failed for ticket %s", ticket_id)
        audit.event("failed", {"stage": "triage", "error": type(e).__name__})
        audit.summary(
            {
                "received_at": received_at,
                "requester_email": requester,
                "subject": subject,
                "status": "failed",
                "reason": f"Triage failed: {type(e).__name__}",
                "duration_ms": int((time.monotonic() - started) * 1000),
            }
        )
        return _json({"ticket_id": ticket_id, "error": f"Triage failed: {type(e).__name__}"}, 502)

    audit.event("triaged", triage)
    logging.info("Ticket %s triaged: %s %s %s", ticket_id, triage["category"], triage["urgency"], triage["recommended_action"])

    action_result = route_action(requester, triage, ticket_id=ticket_id)
    audit.event("routed", action_result)
    logging.info("Ticket %s action: %s %s", ticket_id, action_result["executed_action"], action_result["status"])

    audit.summary(
        {
            "received_at": received_at,
            "requester_email": requester,
            "subject": subject,
            "category": triage["category"],
            "urgency": triage["urgency"],
            "triage_action": triage["recommended_action"],
            "confidence": float(triage["confidence"]),
            "requested_resource": triage.get("requested_resource", ""),
            "triage_source": triage.get("source", ""),
            "executed_action": action_result["executed_action"],
            "status": action_result["status"],
            "reason": action_result["reason"],
            "duration_ms": int((time.monotonic() - started) * 1000),
        }
    )

    return _json(
        {
            "ticket_id": ticket_id,
            "received_at": received_at,
            "requester_email": requester,
            "triage": triage,
            "action_result": action_result,
        }
    )


@app.route(route="approvals/{ticket_id}/decision", methods=["POST"])
def decide_approval(req: func.HttpRequest) -> func.HttpResponse:
    """Approve or deny a pending MFA reset.

    Function-key protected AND, by default, the approver proves who they are with an Entra ID
    access token (APPROVER_AUTH=entra). APPROVER_AUTH=body is the old lab mode that trusts the
    name in the request body; it must be set explicitly, and anything else fails closed.
    """
    ticket_id = req.route_params.get("ticket_id", "")
    if not TICKET_ID_RE.match(ticket_id):
        return _json({"error": "Invalid ticket id"}, 400)

    mode = os.environ.get("APPROVER_AUTH", "entra").strip().lower()
    approver, approver_oid = None, None
    if mode == "entra":
        try:
            who = entra_auth.verify(req.headers.get("Authorization"))
        except entra_auth.AuthError as e:
            logging.warning("Approval auth refused for ticket %s: %s", ticket_id, e.code)
            return _json({"error": e.code}, e.status)
        approver, approver_oid = who.upn, who.oid
    elif mode != "body":
        return _json({"error": "approver_auth_not_configured"}, 503)

    try:
        payload = req.get_json()
    except ValueError:
        return _json({"error": "Body must be valid JSON"}, 400)
    if not isinstance(payload, dict):
        return _json({"error": "Body must be a JSON object"}, 400)

    if mode == "body":
        approver = payload.get("approver")
    # In entra mode a name in the body is ignored: identity comes only from the verified token.
    status, body = approval_flow.process_decision(ticket_id, approver, payload.get("decision"), approver_oid)
    return _json(body, status)
