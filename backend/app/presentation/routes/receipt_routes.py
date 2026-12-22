"""Routes Upload, Pemrosesan, Review, dan Konfirmasi Struk."""

from fastapi import APIRouter, Depends, File, Request, UploadFile, status

from app.business_logic.services.audit_service import AuditService
from app.business_logic.services.receipt_service import ReceiptProcessingService
from app.models.entities import Transaction, User
from app.presentation.dependencies import (
    get_audit_service,
    get_client_ip,
    get_current_user,
    get_receipt_service,
)
from app.schemas.receipt import (
    ReceiptConfirmRequest,
    ReceiptListItemResponse,
    ReceiptUploadResponse,
)
from app.schemas.transaction import TransactionItemResponse, TransactionResponse

router = APIRouter(prefix="/api/receipts", tags=["Receipts"])


def _to_tx_response(tx: Transaction) -> TransactionResponse:
    return TransactionResponse(
        id=tx.id,
        user_id=tx.user_id,
        receipt_id=tx.receipt_id,
        category_id=tx.category_id,
        category_name=tx.category.name if tx.category else None,
        transaction_date=tx.transaction_date,
        store_name=tx.store_name,
        items_subtotal=tx.items_subtotal,
        discount_amount=tx.discount_amount,
        tax_amount=tx.tax_amount,
        service_charge=tx.service_charge,
        other_charges=tx.other_charges,
        rounding_amount=tx.rounding_amount,
        total_amount=tx.total_amount,
        notes=tx.notes,
        created_at=tx.created_at,
        updated_at=tx.updated_at,
        items=[TransactionItemResponse.model_validate(i) for i in tx.items],
    )


@router.post("/upload", response_model=ReceiptUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_receipt(
    request: Request,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    service: ReceiptProcessingService = Depends(get_receipt_service),
    audit_service: AuditService = Depends(get_audit_service),
) -> ReceiptUploadResponse:
    content = await file.read()
    result = service.process_upload(
        user_id=current_user.id,
        filename=file.filename,
        content_type=file.content_type,
        content=content,
    )
    audit_service.log_activity(
        ip_address=get_client_ip(request),
        endpoint="/api/receipts/upload",
        method="POST",
        status_code=201,
        action="RECEIPT_UPLOAD",
        user_id=current_user.id,
        details={"receipt_id": result.receipt_id, "source_type": result.source_type},
    )
    return result


@router.get("", response_model=list[ReceiptListItemResponse], status_code=status.HTTP_200_OK)
def list_receipts(
    current_user: User = Depends(get_current_user),
    service: ReceiptProcessingService = Depends(get_receipt_service),
) -> list[ReceiptListItemResponse]:
    return [ReceiptListItemResponse.model_validate(r) for r in service.list_receipts(current_user.id)]


@router.get("/{receipt_id}", response_model=ReceiptListItemResponse, status_code=status.HTTP_200_OK)
def get_receipt(
    receipt_id: int,
    current_user: User = Depends(get_current_user),
    service: ReceiptProcessingService = Depends(get_receipt_service),
) -> ReceiptListItemResponse:
    return ReceiptListItemResponse.model_validate(service.get_receipt(current_user.id, receipt_id))


@router.get("/{receipt_id}/result", response_model=ReceiptUploadResponse, status_code=status.HTTP_200_OK)
def get_receipt_result(
    receipt_id: int,
    current_user: User = Depends(get_current_user),
    service: ReceiptProcessingService = Depends(get_receipt_service),
) -> ReceiptUploadResponse:
    return service.get_receipt_result(current_user.id, receipt_id)


@router.post("/{receipt_id}/confirm", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def confirm_receipt(
    receipt_id: int,
    payload: ReceiptConfirmRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    service: ReceiptProcessingService = Depends(get_receipt_service),
    audit_service: AuditService = Depends(get_audit_service),
) -> TransactionResponse:
    tx = service.confirm_receipt(current_user.id, receipt_id, payload)
    audit_service.log_activity(
        ip_address=get_client_ip(request),
        endpoint=f"/api/receipts/{receipt_id}/confirm",
        method="POST",
        status_code=201,
        action="RECEIPT_CONFIRM",
        user_id=current_user.id,
        details={"receipt_id": receipt_id, "transaction_id": tx.id},
    )
    return _to_tx_response(tx)


@router.delete("/{receipt_id}", status_code=status.HTTP_200_OK)
def delete_receipt(
    receipt_id: int,
    current_user: User = Depends(get_current_user),
    service: ReceiptProcessingService = Depends(get_receipt_service),
) -> dict:
    service.delete_receipt(current_user.id, receipt_id)
    return {"message": "Struk berhasil dihapus."}
