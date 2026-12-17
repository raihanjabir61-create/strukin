"""Pengujian Materi 1: Immutable LogEntry, MemoryLogTracker & Audit Log DB."""

import pytest
from sqlalchemy.orm import Session

from app.audit_log.memory_tracker import MemoryLogTracker
from app.business_logic.interfaces.log_tracker import LogEntry
from app.business_logic.services.audit_service import AuditService
from app.data_access.repositories.audit_log_repository import SQLAlchemyAuditLogRepository


def test_log_entry_is_immutable() -> None:
    entry = LogEntry(ip_address="192.168.1.1", endpoint="/api/receipts/upload", status_code=200)
    with pytest.raises(AttributeError):
        entry.status_code = 500  # type: ignore[misc]


def test_memory_log_tracker_counts_endpoints_and_unique_ips() -> None:
    tracker = MemoryLogTracker()
    tracker.record_log(LogEntry("10.0.0.1", "/api/transactions", 200))
    tracker.record_log(LogEntry("10.0.0.2", "/api/transactions/999", 404))
    tracker.record_log(LogEntry("10.0.0.1", "/api/receipts/upload", 500))
    tracker.record_log(LogEntry("10.0.0.3", "/api/dashboard/summary", 200))

    assert tracker.get_total_requests() == 4
    assert tracker.get_frequency_by_status() == {200: 2, 404: 1, 500: 1}
    assert tracker.get_endpoints_by_status()[404] == ["/api/transactions/999"]
    assert tracker.get_unique_ips() == {"10.0.0.1", "10.0.0.2", "10.0.0.3"}


def test_audit_service_persists_to_db_and_redacts_secrets(db_session: Session) -> None:
    tracker = MemoryLogTracker()
    repo = SQLAlchemyAuditLogRepository(db_session)
    service = AuditService(audit_repo=repo, memory_tracker=tracker)

    service.log_activity(
        ip_address="127.0.0.1",
        endpoint="/api/auth/login",
        method="POST",
        status_code=200,
        action="USER_LOGIN",
        details={"email": "user@example.com", "password": "secret123"},
    )

    logs = repo.list_recent()
    assert len(logs) == 1
    assert logs[0].action == "USER_LOGIN"
    assert logs[0].details["password"] == "***REDACTED***"
    assert tracker.get_total_requests() == 1
