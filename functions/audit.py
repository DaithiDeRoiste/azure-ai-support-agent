import json
import logging
import os
from datetime import datetime, timezone

from azure.data.tables import TableServiceClient
from azure.identity import DefaultAzureCredential

EVENTS_TABLE = "ticketevents"
TICKETS_TABLE = "tickets"
MAX_DETAIL = 30000

_service = None


def _get_service():
    global _service
    if _service is None:
        account = os.environ["AUDIT_STORAGE_ACCOUNT"]
        _service = TableServiceClient(
            endpoint=f"https://{account}.table.core.windows.net",
            credential=DefaultAzureCredential(),
        )
    return _service


def _now():
    return datetime.now(timezone.utc).isoformat()


class AuditTrail:
    """Audit writes are best effort: a storage problem is logged but never breaks ticket handling."""

    def __init__(self, ticket_id):
        self.ticket_id = ticket_id
        self._seq = 0

    def event(self, name, detail=None):
        self._seq += 1
        try:
            entity = {
                "PartitionKey": self.ticket_id,
                "RowKey": f"{self._seq:03d}_{name}",
                "event": name,
                "timestamp": _now(),
                "detail": json.dumps(detail or {}, default=str)[:MAX_DETAIL],
            }
            _get_service().get_table_client(EVENTS_TABLE).create_entity(entity)
        except Exception:
            logging.exception("Audit event write failed (ticket %s, event %s)", self.ticket_id, name)

    def summary(self, fields):
        try:
            clean = {k: ("" if v is None else v) for k, v in fields.items()}
            day = clean["received_at"][:10].replace("-", "")
            entity = {"PartitionKey": day, "RowKey": self.ticket_id, **clean}
            _get_service().get_table_client(TICKETS_TABLE).upsert_entity(entity)
        except Exception:
            logging.exception("Audit summary write failed (ticket %s)", self.ticket_id)