"""Week 4: the audit trail is best effort and stores no ticket description. Ingest keeps working regardless."""
import json

import azure.functions as func
import pytest

import audit
import function_app
from audit import AuditTrail


# --- AuditTrail -----------------------------------------------------------------------

def test_events_are_numbered_in_order(fake_audit):
    t = AuditTrail("T-1")
    t.event("received", {"a": 1})
    t.event("triaged", {"b": 2})
    t.event("routed", {"c": 3})
    keys = [(r["PartitionKey"], r["RowKey"]) for r in fake_audit.rows("ticketevents")]
    assert keys == [("T-1", "001_received"), ("T-1", "002_triaged"), ("T-1", "003_routed")]


def test_oversized_detail_is_truncated(fake_audit):
    AuditTrail("T-1").event("received", {"blob": "x" * 100_000})
    assert len(fake_audit.rows("ticketevents")[0]["detail"]) == audit.MAX_DETAIL


def test_summary_row_is_keyed_by_utc_day_and_none_becomes_empty_string(fake_audit):
    AuditTrail("T-1").summary({"received_at": "2026-11-26T12:21:00+00:00", "category": None, "status": "completed"})
    row = fake_audit.rows("tickets")[0]
    assert (row["PartitionKey"], row["RowKey"]) == ("20261126", "T-1")
    assert row["category"] == ""


def test_audit_failures_never_raise_and_sequence_still_advances(broken_audit):
    t = AuditTrail("T-1")
    t.event("received", {})          # must not raise
    t.summary({"received_at": "2026-11-26T12:00:00+00:00"})  # must not raise
    assert t._seq == 1


def test_malformed_summary_is_swallowed(fake_audit):
    AuditTrail("T-1").summary({"status": "completed"})  # no received_at: KeyError inside the guarded block
    assert fake_audit.rows("tickets") == []


# --- /api/tickets end to end (fake model, router and storage) -------------------------

TRIAGE = {"category": "account", "urgency": "P2", "recommended_action": "password_reset_flag",
          "summary": "s", "confidence": 0.9, "rationale": "r", "requested_resource": "", "source": "model"}
ROUTED = {"requested_action": "password_reset_flag", "executed_action": "password_reset_flag",
          "status": "completed_mock", "reason": "mock", "details": {}}


def call(body, raw=None):
    handler = function_app.ingest_ticket
    handler = getattr(handler, "get_user_function", lambda: handler)()
    data = raw if raw is not None else json.dumps(body).encode()
    req = func.HttpRequest(method="POST", url="/api/tickets", body=data, headers={"Content-Type": "application/json"})
    resp = handler(req)
    return resp.status_code, json.loads(resp.get_body())


@pytest.fixture
def happy(monkeypatch):
    monkeypatch.setattr(function_app, "triage_ticket", lambda s, d: dict(TRIAGE))
    monkeypatch.setattr(function_app, "route_action", lambda e, t, ticket_id=None: dict(ROUTED))


VALID = {"requester_email": "a@contoso.com", "subject": "Locked out", "description": "SECRET-DESCRIPTION-TEXT"}


def test_ticket_succeeds_when_audit_storage_is_down(happy, broken_audit):
    status, body = call(VALID)
    assert status == 200
    assert body["triage"]["urgency"] == "P2"
    assert body["action_result"]["status"] == "completed_mock"


def test_description_is_never_written_to_the_audit_tables(happy, fake_audit):
    status, _ = call(VALID)
    assert status == 200
    everything = json.dumps(fake_audit.store)
    assert "SECRET-DESCRIPTION-TEXT" not in everything
    received = json.loads(fake_audit.rows("ticketevents")[0]["detail"])
    assert received["description_length"] == len(VALID["description"])


def test_happy_path_writes_received_triaged_routed_and_a_summary(happy, fake_audit):
    call({**VALID, "ticket_id": "T-77"})
    events = [r["RowKey"] for r in fake_audit.rows("ticketevents")]
    assert events == ["001_received", "002_triaged", "003_routed"]
    summary = fake_audit.rows("tickets")[0]
    assert summary["RowKey"] == "T-77" and summary["status"] == "completed_mock"


def test_triage_failure_returns_502_and_is_recorded(monkeypatch, fake_audit):
    def boom(s, d):
        raise RuntimeError("model down")

    monkeypatch.setattr(function_app, "triage_ticket", boom)
    status, body = call({**VALID, "ticket_id": "T-88"})
    assert status == 502
    assert [r["RowKey"] for r in fake_audit.rows("ticketevents")] == ["001_received", "002_failed"]
    summary = fake_audit.rows("tickets")[0]
    assert summary["status"] == "failed" and "RuntimeError" in summary["reason"]


@pytest.mark.parametrize("body", [
    {"subject": "x", "description": "y"},
    {"requester_email": "a@contoso.com", "subject": "  ", "description": "y"},
    {**VALID, "subject": "s" * 201},
    {**VALID, "description": "d" * 4001},
    {**VALID, "ticket_id": "a/b"},
    {**VALID, "ticket_id": "x" * 65},
    {**VALID, "ticket_id": 123},
])
def test_invalid_payloads_are_rejected_without_touching_audit(happy, fake_audit, body):
    status, _ = call(body)
    assert status == 400
    assert fake_audit.store == {}


def test_malformed_json_and_non_object_bodies_are_rejected(happy):
    assert call(None, raw=b"{not json")[0] == 400
    assert call(["a", "list"])[0] == 400
