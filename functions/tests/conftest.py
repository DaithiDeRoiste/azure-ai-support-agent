"""Shared setup: make the function modules importable and keep every test offline."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Real values are never needed: nothing in these tests may reach Azure.
os.environ.setdefault("AUDIT_STORAGE_ACCOUNT", "teststorage")
os.environ.setdefault("AZURE_OPENAI_ENDPOINT", "https://example.invalid/")


class FakeTable:
    def __init__(self, store, name):
        self.store, self.name = store, name

    def create_entity(self, entity):
        self.store.setdefault(self.name, []).append(dict(entity))

    def upsert_entity(self, entity):
        self.store.setdefault(self.name, []).append(dict(entity))


class FakeTableService:
    """Stands in for TableServiceClient and records every entity written."""

    def __init__(self):
        self.store = {}

    def get_table_client(self, name):
        return FakeTable(self.store, name)

    def rows(self, table):
        return self.store.get(table, [])


class BrokenTableService:
    """Every write fails, as in a Table Storage outage or a missing role."""

    def get_table_client(self, name):
        raise RuntimeError("storage unavailable")


@pytest.fixture
def fake_audit(monkeypatch):
    import audit

    svc = FakeTableService()
    monkeypatch.setattr(audit, "_get_service", lambda: svc)
    return svc


@pytest.fixture
def broken_audit(monkeypatch):
    import audit

    monkeypatch.setattr(audit, "_get_service", lambda: BrokenTableService())


@pytest.fixture
def fake_graph(monkeypatch):
    """Configurable directory. Tests set .users / .groups; any unexpected call can be detected via .calls."""
    import action_router

    class FakeGraph:
        def __init__(self):
            self.users = {}   # email(lowercase) -> user dict
            self.groups = {}  # user id -> [group names]
            self.calls = []
            self.error = None

        def get_user(self, upn):
            self.calls.append(("get_user", upn))
            if self.error:
                raise self.error
            return self.users.get(upn.lower())

        def get_user_groups(self, user_id):
            self.calls.append(("get_user_groups", user_id))
            if self.error:
                raise self.error
            return self.groups.get(user_id, [])

    g = FakeGraph()
    monkeypatch.setattr(action_router.graph, "get_user", g.get_user)
    monkeypatch.setattr(action_router.graph, "get_user_groups", g.get_user_groups)
    return g


def make_user(uid="u1", enabled=True, upn="user@contoso.com", **extra):
    return {"id": uid, "accountEnabled": enabled, "userPrincipalName": upn,
            "displayName": "Test User", "department": "IT", "jobTitle": "Analyst", **extra}


def model_reply(**fields):
    """A fake chat-completions response whose message content is the given triage JSON."""
    base = {"category": "account", "urgency": "P2", "recommended_action": "password_reset_flag",
            "summary": "s", "confidence": 0.9, "rationale": "r", "requested_resource": ""}
    base.update(fields)

    class Msg:
        content = json.dumps(base)

    class Choice:
        message = Msg()

    class Resp:
        choices = [Choice()]

    return Resp()
