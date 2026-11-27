"""Week 3 action router: the model suggests, deterministic code decides. No network, fake directory."""
import pytest

import action_router as router
from conftest import make_user

IDENTITY_ACTIONS = ["account_lookup", "group_membership_check", "password_reset_flag", "mfa_reset_flag"]


def triage(action, confidence=0.95, resource="", source="model"):
    return {"recommended_action": action, "confidence": confidence,
            "requested_resource": resource, "source": source}


def route(g, email, tri):
    return router.route_action(email, tri)


# --- actions that never touch identity ------------------------------------------------

@pytest.mark.parametrize("action,executed,status", [
    ("escalate_human", "escalate_human", "escalated"),
    ("no_action", "no_action", "completed"),
    ("send_kb_article", "send_kb_article", "completed_mock"),
])
def test_non_identity_actions_never_call_graph(fake_graph, action, executed, status):
    r = router.route_action("someone@contoso.com", triage(action))
    assert (r["executed_action"], r["status"]) == (executed, status)
    assert fake_graph.calls == []


def test_unknown_action_fails_closed(fake_graph):
    r = router.route_action("a@contoso.com", triage("delete_all_users"))
    assert r["executed_action"] == "escalate_human"
    assert r["requested_action"] == "delete_all_users"
    assert fake_graph.calls == []


def test_content_filter_result_is_always_escalated(fake_graph):
    r = router.route_action("a@contoso.com", triage("account_lookup", 0.99, source="content_filter"))
    assert r["status"] == "escalated"
    assert fake_graph.calls == []


# --- gates on identity actions --------------------------------------------------------

@pytest.mark.parametrize("action", IDENTITY_ACTIONS)
def test_low_confidence_escalates_before_any_lookup(fake_graph, action):
    r = router.route_action("a@contoso.com", triage(action, confidence=0.5))
    assert r["status"] == "escalated"
    assert fake_graph.calls == []


def test_confidence_threshold_boundary(fake_graph):
    fake_graph.users["a@contoso.com"] = make_user()
    below = router.route_action("a@contoso.com", triage("account_lookup", confidence=0.69))
    at = router.route_action("a@contoso.com", triage("account_lookup", confidence=0.70))
    assert below["status"] == "escalated"
    assert at["status"] == "completed"


def test_missing_confidence_is_treated_as_zero(fake_graph):
    r = router.route_action("a@contoso.com", {"recommended_action": "account_lookup", "source": "model"})
    assert r["status"] == "escalated"


@pytest.mark.parametrize("email", ["not-an-email", "a@b", "a b@contoso.com", "../x@contoso.com/..", ""])
def test_invalid_email_is_rejected_before_graph(fake_graph, email):
    r = router.route_action(email, triage("password_reset_flag"))
    assert r["status"] == "escalated"
    assert fake_graph.calls == []


@pytest.mark.parametrize("email", ["admin@contoso.com", "BreakGlass@contoso.com", "breakglass@other-tenant.org"])
def test_protected_accounts_are_escalated_by_name_regardless_of_case_or_domain(fake_graph, email):
    fake_graph.users[email.lower()] = make_user(upn=email)
    r = router.route_action(email, triage("password_reset_flag"))
    assert r["status"] == "escalated"
    assert "Protected" in r["reason"]
    assert fake_graph.calls == []


def test_unknown_requester_is_escalated(fake_graph):
    r = router.route_action("ghost@contoso.com", triage("password_reset_flag"))
    assert r["status"] == "escalated"
    assert "not found" in r["reason"]


@pytest.mark.parametrize("user", [make_user(enabled=False), {"id": "u1", "userPrincipalName": "x@contoso.com"}])
def test_disabled_or_unknown_state_is_escalated(fake_graph, user):
    # A missing accountEnabled field must not be read as "enabled".
    fake_graph.users["x@contoso.com"] = user
    r = router.route_action("x@contoso.com", triage("password_reset_flag"))
    assert r["status"] == "escalated"
    assert "disabled" in r["reason"]


@pytest.mark.parametrize("group", ["IT-Admins", "it-admins"])
@pytest.mark.parametrize("action", IDENTITY_ACTIONS)
def test_privileged_group_members_never_get_automation(fake_graph, group, action):
    fake_graph.users["a@contoso.com"] = make_user("u9")
    fake_graph.groups["u9"] = ["Everyone", group]
    r = router.route_action("a@contoso.com", triage(action, resource="finance"))
    assert r["status"] == "escalated"
    assert r["executed_action"] == "escalate_human"
    assert r["requested_action"] == action
    assert "Privileged" in r["reason"]


def test_any_graph_failure_fails_closed_and_never_raises(fake_graph):
    fake_graph.error = RuntimeError("Graph is down")
    r = router.route_action("a@contoso.com", triage("password_reset_flag"))
    assert r["status"] == "escalated"
    assert "Routing error" in r["reason"]


# --- handlers on the happy path -------------------------------------------------------

@pytest.mark.parametrize("action", ["password_reset_flag", "mfa_reset_flag"])
def test_resets_are_mocked_and_record_intent_only(fake_graph, action):
    fake_graph.users["a@contoso.com"] = make_user(upn="a@contoso.com")
    r = router.route_action("a@contoso.com", triage(action))
    assert r["status"] == "completed_mock"
    assert r["executed_action"] == action
    assert r["details"] == {"intent": action, "target": "a@contoso.com"}


def test_account_lookup_returns_minimal_summary(fake_graph):
    fake_graph.users["a@contoso.com"] = make_user("u1")
    fake_graph.groups["u1"] = ["Finance"]
    r = router.route_action("a@contoso.com", triage("account_lookup"))
    assert r["status"] == "completed"
    assert set(r["details"]) == {"display_name", "department", "job_title", "groups"}
    assert r["details"]["groups"] == ["Finance"]


@pytest.mark.parametrize("groups,is_member", [(["Finance"], True), (["finance"], True), (["Marketing"], False)])
def test_group_membership_check(fake_graph, groups, is_member):
    fake_graph.users["a@contoso.com"] = make_user("u1")
    fake_graph.groups["u1"] = groups
    r = router.route_action("a@contoso.com", triage("group_membership_check", resource="Finance SharePoint"))
    assert r["status"] == "completed"
    assert r["details"] == {"group": "Finance", "is_member": is_member}


@pytest.mark.parametrize("resource", ["payroll", "", None])
def test_unmapped_resource_is_escalated_not_queried(fake_graph, resource):
    # The ticket cannot make the router check an arbitrary group.
    fake_graph.users["a@contoso.com"] = make_user("u1")
    r = router.route_action("a@contoso.com", triage("group_membership_check", resource=resource))
    assert r["status"] == "escalated"
    assert "not mapped" in r["reason"]


# --- Week 7: real MFA reset behind approval --------------------------------------------

import approvals as approvals_mod  # noqa: E402
import okta as okta_mod  # noqa: E402


@pytest.fixture
def okta_on(monkeypatch, fake_graph):
    """Kill switch on, Okta and the approval store faked. reset_factors must never be called."""
    monkeypatch.setenv("OKTA_RESET_ENABLED", "true")
    fake_graph.users["a@contoso.com"] = make_user("u1", upn="a@contoso.com")

    class State:
        okta_user = {"id": "00uA", "status": "ACTIVE", "login": "a@contoso.com"}
        okta_error = None
        request_error = None
        okta_lookups = []
        requests = []

    def get_user(login):
        State.okta_lookups.append(login)
        if State.okta_error:
            raise State.okta_error
        return dict(State.okta_user)

    def request(ticket_id, requester, okta_user_id, target_login, action):
        if State.request_error:
            raise State.request_error
        State.requests.append((ticket_id, requester, okta_user_id, target_login, action))
        return {"expires_utc": "2026-11-27T16:00:00+00:00"}

    def forbidden(*a, **k):
        raise AssertionError("the router must never reset factors")

    State.okta_lookups, State.requests = [], []
    State.okta_error = State.request_error = None
    State.okta_user = {"id": "00uA", "status": "ACTIVE", "login": "a@contoso.com"}
    monkeypatch.setattr(okta_mod, "get_user", get_user)
    monkeypatch.setattr(okta_mod, "reset_factors", forbidden)
    monkeypatch.setattr(approvals_mod, "request", request)
    return State


def mfa(email="a@contoso.com", ticket="T-1", confidence=0.95):
    return router.route_action(email, triage("mfa_reset_flag", confidence), ticket_id=ticket)


def test_mfa_reset_requests_approval_and_does_not_reset(okta_on):
    r = mfa()
    assert (r["status"], r["executed_action"]) == ("pending_approval", "approval_requested")
    assert r["details"]["okta_user_id"] == "00uA" and r["details"]["target"] == "a@contoso.com"
    assert okta_on.requests == [("T-1", "a@contoso.com", "00uA", "a@contoso.com", "mfa_reset_flag")]


def test_kill_switch_off_keeps_the_mock_and_never_touches_okta(okta_on, monkeypatch):
    monkeypatch.setenv("OKTA_RESET_ENABLED", "false")
    r = mfa()
    assert r["status"] == "completed_mock"
    assert okta_on.okta_lookups == [] and okta_on.requests == []


def test_password_reset_stays_mocked_even_with_okta_on(okta_on):
    r = router.route_action("a@contoso.com", triage("password_reset_flag"), ticket_id="T-1")
    assert r["status"] == "completed_mock"
    assert okta_on.okta_lookups == [] and okta_on.requests == []


@pytest.mark.parametrize("error,fragment", [
    (okta_mod.OktaNotFound("x"), "no Okta account"),
    (okta_mod.OktaForbidden("x"), "outside the automation scope"),
    (okta_mod.OktaError("x"), "Okta lookup failed"),
])
def test_okta_lookup_problems_escalate_without_an_approval(okta_on, error, fragment):
    okta_on.okta_error = error
    r = mfa()
    assert r["status"] == "escalated" and fragment in r["reason"]
    assert okta_on.requests == []


@pytest.mark.parametrize("status", ["PROVISIONED", "STAGED", "SUSPENDED", "LOCKED_OUT", "DEPROVISIONED", "RECOVERY", None])
def test_only_active_okta_accounts_qualify(okta_on, status):
    okta_on.okta_user["status"] = status
    r = mfa()
    assert r["status"] == "escalated" and "not ACTIVE" in r["reason"]
    assert okta_on.requests == []


def test_okta_login_must_match_the_requester(okta_on):
    okta_on.okta_user["login"] = "someone.else@contoso.com"
    r = mfa()
    assert r["status"] == "escalated" and "does not match" in r["reason"]
    assert okta_on.requests == []


def test_login_match_is_case_insensitive(okta_on):
    okta_on.okta_user["login"] = "A@Contoso.com"
    assert mfa()["status"] == "pending_approval"


def test_missing_ticket_id_escalates(okta_on):
    r = router.route_action("a@contoso.com", triage("mfa_reset_flag"))
    assert r["status"] == "escalated" and "ticket ID" in r["reason"]
    assert okta_on.okta_lookups == []


def test_duplicate_ticket_does_not_create_a_second_approval(okta_on):
    okta_on.request_error = approvals_mod.AlreadyExists("dup")
    r = mfa()
    assert r["status"] == "escalated" and "already exists" in r["reason"]


def test_approval_storage_failure_fails_closed(okta_on):
    okta_on.request_error = RuntimeError("storage unavailable")
    r = mfa()
    assert r["status"] == "escalated" and "Could not record the approval request" in r["reason"]


def test_graph_gates_still_run_before_okta(okta_on, fake_graph):
    # privileged
    fake_graph.groups["u1"] = ["IT-Admins"]
    assert "Privileged" in mfa()["reason"]
    # disabled
    fake_graph.groups["u1"] = []
    fake_graph.users["a@contoso.com"] = make_user("u1", enabled=False, upn="a@contoso.com")
    assert "disabled" in mfa()["reason"]
    # low confidence, protected name
    assert mfa(confidence=0.4)["status"] == "escalated"
    assert mfa(email="breakglass@contoso.com")["status"] == "escalated"
    assert okta_on.okta_lookups == [] and okta_on.requests == []
