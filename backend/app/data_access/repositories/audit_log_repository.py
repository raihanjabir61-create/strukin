"""Repository SQLAlchemy untuk entitas AuditLog (Materi 1 & 5)."""

from typing import Any
from sqlalchemy.orm import Session

from app.business_logic.interfaces.repositories import IAuditLogRepository
from app.models.entities import AuditLog


class SQLAlchemyAuditLogRepository(IAuditLogRepository):
    def __init__(self, db: Session) -> None:
        self._db = db

    def create(self, **kwargs: Any) -> AuditLog:
        entry = AuditLog(**kwargs)
        self._db.add(entry)
        self._db.commit()
        self._db.refresh(entry)
        return entry

    def list_recent(self, user_id: int | None = None, limit: int = 50) -> list[AuditLog]:
        query = self._db.query(AuditLog)
        if user_id is not None:
            query = query.filter(AuditLog.user_id == user_id)
        return query.order_by(AuditLog.created_at.desc()).limit(limit).all()
