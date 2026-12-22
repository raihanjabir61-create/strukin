"""Skema Pydantic untuk pemrosesan struk dan konfirmasi transaksi."""

from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, Field

from app.business_logic.interfaces.ai_evaluator import GradingSummary


class ExtractedItemSchema(BaseModel):
    item_name: str = Field(..., min_length=1, max_length=200)
    quantity: Decimal = Field(..., gt=0)
    unit_price: Decimal = Field(..., ge=0)
    subtotal: Decimal = Field(..., ge=0)
    suggested_category: str = Field(default="Lainnya")


class ExtractedReceiptPayload(BaseModel):
    store_name: str = Field(default="")
    transaction_date: date | None = None
    items: list[ExtractedItemSchema] = Field(default_factory=list)
    items_subtotal: Decimal = Field(default=Decimal("0.00"), ge=0)
    discount_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    tax_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    service_charge: Decimal = Field(default=Decimal("0.00"), ge=0)
    other_charges: Decimal = Field(default=Decimal("0.00"), ge=0)
    rounding_amount: Decimal = Field(default=Decimal("0.00"))
    total_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    receipt_total: Decimal | None = Field(default=None, ge=0)
    printed_subtotal: Decimal | None = Field(default=None, ge=0)
    tax_included: bool = False
    unidentified_fields: list[str] = Field(default_factory=list)
    needs_user_review: bool = True
    warnings: list[str] = Field(default_factory=list)


class ReceiptUploadResponse(BaseModel):
    receipt_id: int
    processing_status: str
    source_type: str
    fallback_activated: bool
    ocr_text: str | None = None
    extracted_data: ExtractedReceiptPayload | None = None
    evaluation: GradingSummary | None = None


class ReceiptListItemResponse(BaseModel):
    id: int
    image_path: str
    store_name: str | None
    receipt_date: date | None
    processing_status: str
    source_type: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ReceiptConfirmItemInput(BaseModel):
    item_name: str = Field(..., min_length=1, max_length=200)
    quantity: Decimal = Field(..., gt=0)
    unit_price: Decimal = Field(..., ge=0)


class ReceiptConfirmRequest(BaseModel):
    category_id: int = Field(..., gt=0)
    store_name: str = Field(..., min_length=1, max_length=150)
    transaction_date: date
    notes: str | None = None
    discount_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    tax_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    service_charge: Decimal = Field(default=Decimal("0.00"), ge=0)
    other_charges: Decimal = Field(default=Decimal("0.00"), ge=0)
    rounding_amount: Decimal = Field(default=Decimal("0.00"))
    tax_included: bool = False
    items: list[ReceiptConfirmItemInput] = Field(..., min_length=1)
