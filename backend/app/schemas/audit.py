"""Skema Pydantic untuk Audit Log (Materi 1)."""

from datetime import datetime
from pydantic import BaseModel


class AuditLogDBItem(BaseModel):
    id: int
    user_id: int | None
    ip_address: str
    endpoint: str
    method: str
    status_code: int
    action: str
    details: dict | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AuditLogOverviewResponse(BaseModel):
    memory_summary: dict
    database_logs: list[AuditLogDBItem]
