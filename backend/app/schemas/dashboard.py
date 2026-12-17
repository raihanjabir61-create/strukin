"""Skema Pydantic untuk Dashboard & Laporan Periode."""

from datetime import date
from decimal import Decimal
from pydantic import BaseModel


class DashboardSummary(BaseModel):
    month: int | None
    year: int | None
    total_expense: Decimal
    transaction_count: int
    average_expense: Decimal


class CategoryBreakdownItem(BaseModel):
    category_id: int
    category_name: str
    total_amount: Decimal
    transaction_count: int


class TrendPoint(BaseModel):
    period: str
    total_amount: Decimal
    transaction_count: int


class MonthlyReportResponse(BaseModel):
    month: int
    year: int
    summary: DashboardSummary
    by_category: list[CategoryBreakdownItem]
    recent_transactions: list[dict]


class ReportTransactionRow(BaseModel):
    id: int
    transaction_date: date
    store_name: str
    category_name: str
    total_amount: Decimal
