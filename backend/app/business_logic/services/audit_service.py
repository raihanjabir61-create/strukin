"""Service Audit Log yang menggabungkan MemoryLogTracker & DB Repository (Materi 1)."""

from app.audit_log.memory_tracker import MemoryLogTracker
from app.business_logic.interfaces.log_tracker import ILogTracker, LogEntry
from app.business_logic.interfaces.repositories import IAuditLogRepository

# Singleton tracker di memori selama aplikasi berjalan
shared_memory_tracker = MemoryLogTracker()


class AuditService:
    """Mencatat aktivitas ke MemoryLogTracker sekaligus menyimpannya permanen ke database."""

    def __init__(
        self,
        audit_repo: IAuditLogRepository,
        memory_tracker: ILogTracker = shared_memory_tracker,
    ) -> None:
        self._repo = audit_repo
        self._tracker = memory_tracker

    def log_activity(
        self,
        *,
        ip_address: str,
        endpoint: str,
        method: str,
        status_code: int,
        action: str,
        user_id: int | None = None,
        details: dict | None = None,
    ) -> None:
        entry = LogEntry(
            ip_address=ip_address,
            endpoint=endpoint,
            status_code=int(status_code),
        )
        self._tracker.record_log(entry)

        safe_details = self._sanitize_details(details)
        self._repo.create(
            user_id=user_id,
            ip_address=ip_address,
            endpoint=endpoint,
            method=method,
            status_code=int(status_code),
            action=action,
            details=safe_details,
        )

    def get_overview(self, user_id: int) -> dict:
        summary = (
            self._tracker.get_summary()
            if hasattr(self._tracker, "get_summary")
            else {"frequency_by_status": self._tracker.get_frequency_by_status()}
        )
        db_logs = self._repo.list_recent(user_id=user_id, limit=50)
        return {"memory_summary": summary, "database_logs": db_logs}

    @staticmethod
    def _sanitize_details(details: dict | None) -> dict | None:
        if not details:
            return None
        forbidden_keys = {"password", "password_hash", "token", "access_token", "secret", "secret_token"}
        return {
            k: ("***REDACTED***" if k.lower() in forbidden_keys else v)
            for k, v in details.items()
        }
