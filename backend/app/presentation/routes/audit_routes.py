"""Routes Audit Log (Materi 1)."""

from fastapi import APIRouter, Depends, status

from app.business_logic.services.audit_service import AuditService
from app.models.entities import User
from app.presentation.dependencies import get_audit_service, get_current_user
from app.schemas.audit import AuditLogDBItem, AuditLogOverviewResponse

router = APIRouter(prefix="/api/audit-logs", tags=["Audit Logs"])


@router.get("", response_model=AuditLogOverviewResponse, status_code=status.HTTP_200_OK)
def get_audit_logs(
    current_user: User = Depends(get_current_user),
    audit_service: AuditService = Depends(get_audit_service),
) -> AuditLogOverviewResponse:
    overview = audit_service.get_overview(current_user.id)
    return AuditLogOverviewResponse(
        memory_summary=overview["memory_summary"],
        database_logs=[AuditLogDBItem.model_validate(item) for item in overview["database_logs"]],
    )
