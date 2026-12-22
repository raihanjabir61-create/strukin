"""Routes CRUD Transaksi."""

from fastapi import APIRouter, Depends, Query, Request, status

from app.business_logic.services.audit_service import AuditService
from app.business_logic.services.transaction_service import TransactionService
from app.models.entities import Transaction, User
from app.presentation.dependencies import (
    get_audit_service,
    get_client_ip,
    get_current_user,
    get_transaction_service,
)
from app.schemas.transaction import (
    TransactionCreate,
    TransactionItemResponse,
    TransactionResponse,
    TransactionUpdate,
)

router = APIRouter(prefix="/api/transactions", tags=["Transactions"])


def _to_response(tx: Transaction) -> TransactionResponse:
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


@router.post("", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def create_transaction(
    payload: TransactionCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    service: TransactionService = Depends(get_transaction_service),
    audit_service: AuditService = Depends(get_audit_service),
) -> TransactionResponse:
    tx = service.create_transaction(current_user.id, payload)
    audit_service.log_activity(
        ip_address=get_client_ip(request),
        endpoint="/api/transactions",
        method="POST",
        status_code=201,
        action="TRANSACTION_CREATE",
        user_id=current_user.id,
        details={"transaction_id": tx.id, "total_amount": str(tx.total_amount)},
    )
    return _to_response(tx)


@router.get("", response_model=list[TransactionResponse], status_code=status.HTTP_200_OK)
def list_transactions(
    month: int | None = Query(default=None, ge=1, le=12),
    year: int | None = Query(default=None, ge=2000, le=2100),
    category_id: int | None = Query(default=None, gt=0),
    current_user: User = Depends(get_current_user),
    service: TransactionService = Depends(get_transaction_service),
) -> list[TransactionResponse]:
    txs = service.list_transactions(
        user_id=current_user.id, month=month, year=year, category_id=category_id
    )
    return [_to_response(tx) for tx in txs]


@router.get("/{transaction_id}", response_model=TransactionResponse, status_code=status.HTTP_200_OK)
def get_transaction(
    transaction_id: int,
    current_user: User = Depends(get_current_user),
    service: TransactionService = Depends(get_transaction_service),
) -> TransactionResponse:
    return _to_response(service.get_transaction(current_user.id, transaction_id))


@router.put("/{transaction_id}", response_model=TransactionResponse, status_code=status.HTTP_200_OK)
def update_transaction(
    transaction_id: int,
    payload: TransactionUpdate,
    request: Request,
    current_user: User = Depends(get_current_user),
    service: TransactionService = Depends(get_transaction_service),
    audit_service: AuditService = Depends(get_audit_service),
) -> TransactionResponse:
    tx = service.update_transaction(current_user.id, transaction_id, payload)
    audit_service.log_activity(
        ip_address=get_client_ip(request),
        endpoint=f"/api/transactions/{transaction_id}",
        method="PUT",
        status_code=200,
        action="TRANSACTION_UPDATE",
        user_id=current_user.id,
        details={"transaction_id": tx.id},
    )
    return _to_response(tx)


@router.delete("/{transaction_id}", status_code=status.HTTP_200_OK)
def delete_transaction(
    transaction_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    service: TransactionService = Depends(get_transaction_service),
    audit_service: AuditService = Depends(get_audit_service),
) -> dict:
    service.delete_transaction(current_user.id, transaction_id)
    audit_service.log_activity(
        ip_address=get_client_ip(request),
        endpoint=f"/api/transactions/{transaction_id}",
        method="DELETE",
        status_code=200,
        action="TRANSACTION_DELETE",
        user_id=current_user.id,
        details={"transaction_id": transaction_id},
    )
    return {"message": "Transaksi berhasil dihapus."}
