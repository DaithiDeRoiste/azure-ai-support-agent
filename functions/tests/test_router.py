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
