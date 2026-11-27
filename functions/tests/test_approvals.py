"""Approval store: state machine, single use, expiry, self-approval, fail-closed storage."""
from datetime import datetime, timedelta, timezone

import pytest
from azure.core import MatchConditions
from azure.core.exceptions import (
    ResourceExistsError,
    ResourceModifiedError,
    ResourceNotFoundError,
)

import approvals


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


@pytest.fixture
def table(monkeypatch):
    t = FakeApprovalTable()
    monkeypatch.setattr(approvals.audit, "_get_service", lambda: FakeService(t))
    return t


def make(ticket="T-1", requester="Alice.Fed@davidhomelab.online"):
    return approvals.request(ticket, requester, "00uABC", "alice.fed@davidhomelab.online", "mfa_reset_flag")


def status(table, ticket="T-1"):
    return table.rows[(ticket, "approval")][0]["status"]


# ---- request ----------------------------------------------------------------

def test_request_records_pending_with_expiry(table):
    row = make()
    assert row["status"] == "pending"
    assert row["requester"] == "alice.fed@davidhomelab.online"  # normalised
    assert row["okta_user_id"] == "00uABC"
    issued = datetime.fromisoformat(row["requested_utc"])
    expires = datetime.fromisoformat(row["expires_utc"])
    assert expires - issued == timedelta(hours=approvals.TTL_HOURS)


def test_duplicate_request_is_refused(table):
    make()
    with pytest.raises(approvals.AlreadyExists):
        make()


def test_storage_failure_on_request_propagates(monkeypatch):
    def boom():
        raise RuntimeError("storage unavailable")
    monkeypatch.setattr(approvals.audit, "_get_service", boom)
    with pytest.raises(RuntimeError):
        make()  # not swallowed: the router must fail closed


# ---- decide -----------------------------------------------------------------

def test_approve_by_different_person(table):
    make()
    row = approvals.decide("T-1", "Bob.Approver@Fixify.test", True)
    assert row["status"] == "approved" and row["approver"] == "bob.approver@fixify.test"
    assert status(table) == "approved"


def test_deny(table):
    make()
    assert approvals.decide("T-1", "bob@x.test", False)["status"] == "denied"
    assert status(table) == "denied"


def test_self_approval_refused_case_insensitively(table):
    make()
    with pytest.raises(approvals.SelfApproval):
        approvals.decide("T-1", "ALICE.FED@davidhomelab.online", True)
    assert status(table) == "pending"


def test_blank_approver_refused(table):
    make()
    for who in ("", "   ", None):
        with pytest.raises(approvals.ApprovalError):
            approvals.decide("T-1", who, True)
    assert status(table) == "pending"


def test_unknown_ticket(table):
    with pytest.raises(approvals.NotFound):
        approvals.decide("NOPE", "bob@x.test", True)


@pytest.mark.parametrize("first", [True, False])
def test_cannot_decide_twice(table, first):
    make()
    approvals.decide("T-1", "bob@x.test", first)
    with pytest.raises(approvals.AlreadyDecided):
        approvals.decide("T-1", "carol@x.test", True)


def test_expired_request_cannot_be_approved_and_is_marked(table, monkeypatch):
    make()
    later = datetime.now(timezone.utc) + timedelta(hours=approvals.TTL_HOURS, seconds=1)
    monkeypatch.setattr(approvals, "_utcnow", lambda: later)
    with pytest.raises(approvals.Expired):
        approvals.decide("T-1", "bob@x.test", True)
    assert status(table) == "expired"


def test_just_before_expiry_is_still_valid(table, monkeypatch):
    make()
    almost = datetime.now(timezone.utc) + timedelta(hours=approvals.TTL_HOURS) - timedelta(seconds=5)
    monkeypatch.setattr(approvals, "_utcnow", lambda: almost)
    assert approvals.decide("T-1", "bob@x.test", True)["status"] == "approved"


def test_concurrent_approvers_only_one_wins(table):
    """A second approver changes the row between our read and our write."""
    make()
    table.after_get = lambda: approvals.decide("T-1", "carol@x.test", True)
    with pytest.raises(approvals.Conflict):
        approvals.decide("T-1", "bob@x.test", True)
    assert table.rows[("T-1", "approval")][0]["approver"] == "carol@x.test"


# ---- finish -----------------------------------------------------------------

def test_finish_after_approval(table):
    make()
    approvals.decide("T-1", "bob@x.test", True)
    approvals.finish("T-1", True, "ok")
    assert status(table) == "executed"


def test_finish_failure_recorded(table):
    make()
    approvals.decide("T-1", "bob@x.test", True)
    approvals.finish("T-1", False, "x" * 900)
    row = table.rows[("T-1", "approval")][0]
    assert row["status"] == "failed" and len(row["result"]) == 500


def test_cannot_finish_unapproved(table):
    make()
    with pytest.raises(approvals.AlreadyDecided):
        approvals.finish("T-1", True)


def test_cannot_execute_twice(table):
    make()
    approvals.decide("T-1", "bob@x.test", True)
    approvals.finish("T-1", True)
    with pytest.raises(approvals.AlreadyDecided):
        approvals.finish("T-1", True)
    with pytest.raises(approvals.AlreadyDecided):
        approvals.decide("T-1", "carol@x.test", True)


def test_get_returns_public_dict_or_none(table):
    assert approvals.get("T-1") is None
    make()
    row = approvals.get("T-1")
    assert row["ticket_id"] == "T-1" and "PartitionKey" not in row
