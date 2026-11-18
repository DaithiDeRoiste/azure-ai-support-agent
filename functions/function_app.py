import json
import logging
import os
import uuid
from datetime import datetime, timezone

import azure.functions as func
import requests
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

from action_router import route_action
from triage import triage_ticket

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)

MAX_SUBJECT = 200
MAX_DESCRIPTION = 4000


def _json(body, status=200):
    return func.HttpResponse(json.dumps(body, indent=2), status_code=status, mimetype="application/json")


@app.route(route="tickets", methods=["POST"])
def ingest_ticket(req: func.HttpRequest) -> func.HttpResponse:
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
    if len(subject) > MAX_SUBJECT or len(description) > MAX_DESCRIPTION:
        return _json({"error": "Subject or description too long"}, 400)

    ticket_id = str(payload.get("ticket_id") or uuid.uuid4())
    received_at = datetime.now(timezone.utc).isoformat()

    try:
        triage = triage_ticket(subject, description)
    except Exception as e:
        logging.exception("Triage failed for ticket %s", ticket_id)
        return _json({"ticket_id": ticket_id, "error": f"Triage failed: {type(e).__name__}"}, 502)

    logging.info("Ticket %s triaged: %s %s %s", ticket_id, triage["category"], triage["urgency"], triage["recommended_action"])
    action_result = route_action(payload["requester_email"].strip(), triage)
    logging.info("Ticket %s action: %s %s", ticket_id, action_result["executed_action"], action_result["status"])
    return _json(
        {
            "ticket_id": ticket_id,
            "received_at": received_at,
            "requester_email": payload["requester_email"].strip(),
            "triage": triage,
            "action_result": action_result,
        }
    )


@app.route(route="smoketest", methods=["GET"])
def smoketest(req: func.HttpRequest) -> func.HttpResponse:
    result = {}
    cred = DefaultAzureCredential()

    try:
        client = SecretClient(vault_url=os.environ["KEY_VAULT_URL"], credential=cred)
        value = client.get_secret("smoke-test").value
        result["keyvault"] = f"ok (secret length {len(value)})"
    except Exception as e:
        result["keyvault"] = f"error: {type(e).__name__}: {str(e)[:150]}"

    try:
        token = cred.get_token("https://graph.microsoft.com/.default").token
        r = requests.get(
            "https://graph.microsoft.com/v1.0/users?$top=1&$select=id",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        result["graph"] = {"status": r.status_code}
        if not r.ok:
            result["graph"]["detail"] = r.text[:150]
    except Exception as e:
        result["graph"] = f"error: {type(e).__name__}: {str(e)[:150]}"

    return _json(result)