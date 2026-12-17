"""Skema Pydantic untuk transaksi dan detail item (Materi 6)."""

from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, Field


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
    items: list[TransactionItemInput] = Field(..., min_length=1)


class TransactionUpdate(BaseModel):
    category_id: int | None = Field(default=None, gt=0)
    transaction_date: date | None = None
    store_name: str | None = Field(default=None, min_length=1, max_length=150)
    notes: str | None = None
    items: list[TransactionItemInput] | None = Field(default=None, min_length=1)


class TransactionResponse(BaseModel):
    id: int
    user_id: int
    receipt_id: int | None
    category_id: int
    category_name: str | None = None
    transaction_date: date
    store_name: str
    total_amount: Decimal
    notes: str | None
    created_at: datetime
    updated_at: datetime
    items: list[TransactionItemResponse] = Field(default_factory=list)

    model_config = {"from_attributes": True}
