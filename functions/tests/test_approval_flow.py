"""Approve/deny flow: the only path that may reset factors, and every way it must refuse."""
import json
from datetime import datetime, timedelta, timezone

import azure.functions as func
import pytest

import approval_flow
import approvals
import function_app
import okta
from conftest import make_user

REQUESTER = "a@contoso.com"


class Okta:
    user = None
    get_error = None
    reset_error = None
    resets = []


@pytest.fixture
def env(monkeypatch, fake_audit, fake_graph):
    fake_graph.users[REQUESTER] = make_user("u1", upn=REQUESTER)
    fake_graph.groups["u1"] = ["Everyone"]
    Okta.user = {"id": "00uA", "status": "ACTIVE", "login": REQUESTER}
    Okta.get_error = Okta.reset_error = None
    Okta.resets = []

    def get_user(login):
        if Okta.get_error:
            raise Okta.get_error
        return dict(Okta.user)

    def reset_factors(user_id):
        Okta.resets.append(user_id)
        if Okta.reset_error:
            raise Okta.reset_error

    monkeypatch.setattr(okta, "get_user", get_user)
    monkeypatch.setattr(okta, "reset_factors", reset_factors)
    fake_audit.store["tickets"] = [
        {"PartitionKey": "20261127", "RowKey": "T-1", "status": "pending_approval",
         "executed_action": "approval_requested", "reason": "Human approval required"}
    ]
    approvals.request("T-1", REQUESTER, "00uA", REQUESTER, "mfa_reset_flag")
    return fake_audit


def approve(who="bob@fixify.test", ticket="T-1"):
    return approval_flow.process_decision(ticket, who, "approve")


def row(env, ticket="T-1"):
    return env.approvals.rows[(ticket, "approval")][0]


def summary(env):
    return env.store["tickets"][0]


def events(env):
    return [r["RowKey"] for r in env.rows("ticketevents")]


# ---- happy path and deny ----------------------------------------------------------------

def test_approve_resets_exactly_once_and_records_everything(env):
    status, body = approve("Bob@Fixify.test")
    assert status == 200 and body["status"] == "executed" and body["approver"] == "bob@fixify.test"
    assert Okta.resets == ["00uA"]
    assert row(env)["status"] == "executed"
    assert events(env) == ["101_approved", "102_executed"]
    assert summary(env)["status"] == "completed" and summary(env)["executed_action"] == "mfa_reset_flag"
    assert "bob@fixify.test" in summary(env)["reason"]


def test_deny_never_touches_okta(env):
    status, body = approval_flow.process_decision("T-1", "bob@fixify.test", "deny")
    assert status == 200 and body["status"] == "denied"
    assert Okta.resets == []
    assert row(env)["status"] == "denied"
    assert events(env) == ["101_denied"]
    assert summary(env)["status"] == "escalated"


# ---- refusals before any reset ----------------------------------------------------------

def test_self_approval_is_refused(env):
    status, body = approve(REQUESTER.upper())
    assert status == 403 and body["error"] == "self_approval"
    assert Okta.resets == [] and row(env)["status"] == "pending"
    assert events(env) == ["101_approval_refused"]


def test_unknown_ticket(env):
    assert approve(ticket="NOPE")[0] == 404
    assert Okta.resets == []


def test_second_approval_cannot_reset_again(env):
    assert approve("bob@fixify.test")[0] == 200
    status, body = approve("carol@fixify.test")
    assert status == 409 and body["error"] == "already_decided"
    assert Okta.resets == ["00uA"]  # still exactly one reset


def test_expired_request_is_refused_and_ticket_goes_to_a_human(env, monkeypatch):
    later = datetime.now(timezone.utc) + timedelta(hours=approvals.TTL_HOURS, seconds=1)
    monkeypatch.setattr(approvals, "_utcnow", lambda: later)
    status, body = approve()
    assert status == 410 and body["error"] == "expired"
    assert Okta.resets == [] and row(env)["status"] == "expired"
    assert summary(env)["status"] == "escalated"


@pytest.mark.parametrize("decision", ["", "yes", "APPROVE", None, 5])
def test_bad_decision_value(env, decision):
    assert approval_flow.process_decision("T-1", "bob@x.test", decision)[0] == 400
    assert row(env)["status"] == "pending"


@pytest.mark.parametrize("who", ["", "   ", None, 7, "x" * 101])
def test_bad_approver_value(env, who):
    assert approval_flow.process_decision("T-1", who, "approve")[0] == 400
    assert Okta.resets == [] and row(env)["status"] == "pending"


def test_concurrent_decision_conflict(env, monkeypatch):
    def conflict(*a, **k):
        raise approvals.Conflict("x")
    monkeypatch.setattr(approvals, "decide", conflict)
    assert approve()[0] == 409 and Okta.resets == []


def test_approval_store_outage_fails_closed(env, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("storage down")
    monkeypatch.setattr(approvals, "decide", boom)
    status, body = approve()
    assert status == 503 and Okta.resets == []


# ---- gates re-checked at execution time ---------------------------------------------------

def test_requester_disabled_after_request(env, fake_graph):
    fake_graph.users[REQUESTER] = make_user("u1", enabled=False, upn=REQUESTER)
    status, body = approve()
    assert status == 409 and body["status"] == "blocked" and "disabled" in body["reason"]
    assert Okta.resets == [] and row(env)["status"] == "failed"
    assert summary(env)["status"] == "failed" and "execution_blocked" in events(env)[-1]


def test_requester_deleted_after_request(env, fake_graph):
    fake_graph.users.clear()
    assert approve()[0] == 409 and Okta.resets == []


def test_requester_became_privileged_after_request(env, fake_graph):
    fake_graph.groups["u1"] = ["IT-Admins"]
    status, body = approve()
    assert status == 409 and "privileged" in body["reason"] and Okta.resets == []


def test_okta_account_swapped_after_request(env):
    Okta.user["id"] = "00uDIFFERENT"
    status, body = approve()
    assert status == 409 and "no longer matches" in body["reason"] and Okta.resets == []


@pytest.mark.parametrize("st", ["SUSPENDED", "LOCKED_OUT", "DEPROVISIONED", "PROVISIONED", None])
def test_okta_account_no_longer_active(env, st):
    Okta.user["status"] = st
    status, body = approve()
    assert status == 409 and "not ACTIVE" in body["reason"] and Okta.resets == []


def test_protected_account(env):
    approvals.request("T-2", "breakglass@contoso.com", "00uB", "breakglass@contoso.com", "mfa_reset_flag")
    status, body = approve(ticket="T-2")
    assert status == 409 and "Protected" in body["reason"] and Okta.resets == []


# ---- Okta failures --------------------------------------------------------------------------

def test_okta_lookup_forbidden(env):
    Okta.get_error = okta.OktaForbidden("Okta refused the request: HTTP 403 E0000006")
    status, body = approve()
    assert status == 502 and body["status"] == "failed" and Okta.resets == []
    assert row(env)["status"] == "failed" and summary(env)["status"] == "failed"


def test_okta_reset_error_is_reported_and_not_retried(env):
    Okta.reset_error = okta.OktaError("Okta returned HTTP 500 E0000009")
    status, body = approve()
    assert status == 502 and body["status"] == "failed"
    assert Okta.resets == ["00uA"]  # tried once, never again
    assert row(env)["status"] == "failed" and "execution_failed" in events(env)[-1]
    assert summary(env)["executed_action"] == "none"


def test_unexpected_exception_does_not_leak_details(env, fake_graph):
    fake_graph.error = RuntimeError("password=hunter2")
    status, body = approve()
    assert status == 502 and "hunter2" not in json.dumps(body)
    assert "hunter2" not in row(env)["result"] and Okta.resets == []


def test_failed_approval_cannot_be_retried(env):
    Okta.reset_error = okta.OktaError("boom")
    approve()
    Okta.reset_error = None
    assert approve("carol@fixify.test")[0] == 409
    assert Okta.resets == ["00uA"]


def test_bookkeeping_failure_after_reset_still_reports_the_reset(env, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("storage down")
    monkeypatch.setattr(approvals, "finish", boom)
    status, body = approve()
    assert status == 200 and body["status"] == "executed" and Okta.resets == ["00uA"]
    assert "finish_failed" in " ".join(events(env))


def test_storage_outage_everywhere_fails_closed(env, monkeypatch):
    import audit
    monkeypatch.setattr(audit, "_get_service", lambda: (_ for _ in ()).throw(RuntimeError("x")))
    # approvals also reads audit._get_service, so decide() itself fails: no reset happens
    status, _ = approve()
    assert status == 503 and Okta.resets == []


def test_dashboard_summary_failure_does_not_undo_a_reset(env, monkeypatch):
    from conftest import FakeTable

    def boom(self, *a, **k):
        raise RuntimeError("tickets table unavailable")
    monkeypatch.setattr(FakeTable, "query_entities", boom)
    status, body = approve()
    assert status == 200 and body["status"] == "executed" and Okta.resets == ["00uA"]
    assert row(env)["status"] == "executed"


# ---- HTTP route ------------------------------------------------------------------------------

def call(ticket_id, body=None, raw=None):
    handler = function_app.decide_approval
    handler = getattr(handler, "get_user_function", lambda: handler)()
    data = raw if raw is not None else json.dumps(body).encode()
    req = func.HttpRequest(method="POST", url=f"/api/approvals/{ticket_id}/decision", body=data,
                           headers={"Content-Type": "application/json"}, route_params={"ticket_id": ticket_id})
    resp = handler(req)
    return resp.status_code, json.loads(resp.get_body())


def test_route_end_to_end(env):
    status, body = call("T-1", {"approver": "bob@fixify.test", "decision": "approve"})
    assert status == 200 and body["status"] == "executed" and Okta.resets == ["00uA"]


@pytest.mark.parametrize("ticket", ["../x", "a b", "x" * 65, "a;b"])
def test_route_rejects_bad_ticket_ids(env, ticket):
    assert call(ticket, {"approver": "b", "decision": "approve"})[0] == 400
    assert Okta.resets == []


def test_route_rejects_bad_bodies(env):
    assert call("T-1", raw=b"not json")[0] == 400
    assert call("T-1", raw=b'["list"]')[0] == 400
    assert call("T-1", {"decision": "approve"})[0] == 400  # no approver
    assert Okta.resets == []
