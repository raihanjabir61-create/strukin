"""Skema Pydantic untuk transaksi dan detail item (Materi 6)."""

from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, Field, computed_field


class TransactionItemInput(BaseModel):
    item_name: str = Field(..., min_length=1, max_length=200)
    quantity: Decimal = Field(..., gt=0)
    unit_price: Decimal = Field(..., ge=0)


class TransactionItemResponse(BaseModel):
    id: int
    item_name: str
    quantity: Decimal
    unit_price: Decimal
    subtotal: Decimal

    model_config = {"from_attributes": True}


class TransactionCreate(BaseModel):
    category_id: int = Field(..., gt=0)
    transaction_date: date
    store_name: str = Field(..., min_length=1, max_length=150)
    notes: str | None = None
    discount_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    tax_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    service_charge: Decimal = Field(default=Decimal("0.00"), ge=0)
    other_charges: Decimal = Field(default=Decimal("0.00"), ge=0)
    rounding_amount: Decimal = Field(default=Decimal("0.00"))
    tax_included: bool = False
    items: list[TransactionItemInput] = Field(..., min_length=1)


class TransactionUpdate(BaseModel):
    category_id: int | None = Field(default=None, gt=0)
    transaction_date: date | None = None
    store_name: str | None = Field(default=None, min_length=1, max_length=150)
    notes: str | None = None
    discount_amount: Decimal | None = Field(default=None, ge=0)
    tax_amount: Decimal | None = Field(default=None, ge=0)
    service_charge: Decimal | None = Field(default=None, ge=0)
    other_charges: Decimal | None = Field(default=None, ge=0)
    rounding_amount: Decimal | None = None
    tax_included: bool = False
    items: list[TransactionItemInput] | None = Field(default=None, min_length=1)


class TransactionResponse(BaseModel):
    id: int
    user_id: int
    receipt_id: int | None
    category_id: int
    category_name: str | None = None
    transaction_date: date
    store_name: str
    items_subtotal: Decimal = Decimal("0.00")
    discount_amount: Decimal = Decimal("0.00")
    tax_amount: Decimal = Decimal("0.00")
    service_charge: Decimal = Decimal("0.00")
    other_charges: Decimal = Decimal("0.00")
    rounding_amount: Decimal = Decimal("0.00")
    total_amount: Decimal
    notes: str | None
    created_at: datetime
    updated_at: datetime
    items: list[TransactionItemResponse] = Field(default_factory=list)

    @computed_field
    @property
    def grand_total(self) -> Decimal:
        return self.total_amount

    model_config = {"from_attributes": True}
