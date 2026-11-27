"""Shared setup: make the function modules importable and keep every test offline."""
import json
import os
import sys

import pytest
from azure.core import MatchConditions
from azure.core.exceptions import ResourceExistsError, ResourceModifiedError, ResourceNotFoundError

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

    def query_entities(self, query_filter, parameters=None):
        assert query_filter == "RowKey eq @id"
        return [dict(r) for r in self.store.get(self.name, []) if r["RowKey"] == parameters["id"]]

    def update_entity(self, entity, mode="merge"):
        assert mode == "merge"
        for row in self.store.get(self.name, []):
            if (row["PartitionKey"], row["RowKey"]) == (entity["PartitionKey"], entity["RowKey"]):
                row.update(entity)
                return
        raise KeyError("no such row")


class FakeTableService:
    """Stands in for TableServiceClient and records every entity written."""

    def __init__(self):
        self.store = {}
        self.approvals = FakeApprovalTable()  # same service serves the approvals table

    def get_table_client(self, name):
        if name == "approvals":
            return self.approvals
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


class FakeEntity(dict):
    def __init__(self, data, etag):
        super().__init__(data)
        self.metadata = {"etag": etag}


class FakeApprovalTable:
    """Implements just enough of TableClient, including ETag checks."""

    def __init__(self):
        self.rows = {}
        self.version = 0
        self.after_get = None  # hook: simulate a concurrent writer between read and write

    def create_entity(self, entity):
        key = (entity["PartitionKey"], entity["RowKey"])
        if key in self.rows:
            raise ResourceExistsError("exists")
        self.version += 1
        self.rows[key] = (dict(entity), f"v{self.version}")

    def get_entity(self, partition_key, row_key):
        key = (partition_key, row_key)
        if key not in self.rows:
            raise ResourceNotFoundError("missing")
        data, etag = self.rows[key]
        ent = FakeEntity(data, etag)
        if self.after_get:
            hook, self.after_get = self.after_get, None
            hook()
        return ent

    def update_entity(self, entity, mode, etag, match_condition):
        assert mode == "merge" and match_condition == MatchConditions.IfNotModified
        key = (entity["PartitionKey"], entity["RowKey"])
        data, current = self.rows[key]
        if etag != current:
            raise ResourceModifiedError("etag mismatch")
        self.version += 1
        data.update(entity)
        self.rows[key] = (data, f"v{self.version}")


class FakeService:
    def __init__(self, table):
        self.table = table

    def get_table_client(self, name):
        assert name == "approvals"
        return self.table
