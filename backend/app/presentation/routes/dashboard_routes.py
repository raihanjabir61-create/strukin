"""Routes Dashboard & Laporan Pengeluaran Periode."""

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.business_logic.services.report_service import ReportService
from app.database.session import get_db
from app.models.entities import Category, Transaction, User
from app.presentation.dependencies import get_current_user, get_report_service
from app.schemas.dashboard import (
    CategoryBreakdownItem,
    DashboardSummary,
    MonthlyReportResponse,
    ReportTransactionRow,
    TrendPoint,
)

router = APIRouter(tags=["Dashboard & Reports"])


@router.get("/api/dashboard/public-overview", status_code=status.HTTP_200_OK)
def public_overview(db: Session = Depends(get_db)) -> dict:
    """Ringkasan agregat non-sensitif untuk perbandingan halaman CSR & SSR (Materi 10)."""
    tx_count = db.query(func.count(Transaction.id)).scalar() or 0
    total_amount = db.query(func.coalesce(func.sum(Transaction.total_amount), 0)).scalar()
    cat_count = db.query(func.count(Category.id)).scalar() or 0
    total_dec = Decimal(str(total_amount)).quantize(Decimal("0.01"))
    avg_dec = (total_dec / tx_count).quantize(Decimal("0.01")) if tx_count > 0 else Decimal("0.00")

    rows = (
        db.query(Category.name, func.count(Transaction.id), func.coalesce(func.sum(Transaction.total_amount), 0))
        .outerjoin(Transaction, Transaction.category_id == Category.id)
        .group_by(Category.id, Category.name)
        .order_by(Category.id.asc())
        .all()
    )
    categories = [
        {
            "category_name": name,
            "transaction_count": int(cnt),
            "total_amount": str(Decimal(str(tot)).quantize(Decimal("0.01"))),
        }
        for name, cnt, tot in rows
    ]
    return {
        "total_expense": str(total_dec),
        "transaction_count": int(tx_count),
        "average_expense": str(avg_dec),
        "category_count": int(cat_count),
        "categories": categories,
    }


@router.get("/api/dashboard/summary", response_model=DashboardSummary, status_code=status.HTTP_200_OK)
def dashboard_summary(
    month: int | None = Query(default=None, ge=1, le=12),
    year: int | None = Query(default=None, ge=2000, le=2100),
    current_user: User = Depends(get_current_user),
    service: ReportService = Depends(get_report_service),
) -> DashboardSummary:
    return service.get_summary(current_user.id, month=month, year=year)


@router.get(
    "/api/dashboard/categories",
    response_model=list[CategoryBreakdownItem],
    status_code=status.HTTP_200_OK,
)
def dashboard_categories(
    month: int | None = Query(default=None, ge=1, le=12),
    year: int | None = Query(default=None, ge=2000, le=2100),
    current_user: User = Depends(get_current_user),
    service: ReportService = Depends(get_report_service),
) -> list[CategoryBreakdownItem]:
    return service.get_category_breakdown(current_user.id, month=month, year=year)


@router.get("/api/dashboard/trends", response_model=list[TrendPoint], status_code=status.HTTP_200_OK)
def dashboard_trends(
    month: int | None = Query(default=None, ge=1, le=12),
    year: int | None = Query(default=None, ge=2000, le=2100),
    current_user: User = Depends(get_current_user),
    service: ReportService = Depends(get_report_service),
) -> list[TrendPoint]:
    return service.get_trends(current_user.id, month=month, year=year)


@router.get("/api/reports/monthly", response_model=MonthlyReportResponse, status_code=status.HTTP_200_OK)
def monthly_report(
    month: int = Query(default_factory=lambda: date.today().month, ge=1, le=12),
    year: int = Query(default_factory=lambda: date.today().year, ge=2000, le=2100),
    current_user: User = Depends(get_current_user),
    service: ReportService = Depends(get_report_service),
) -> MonthlyReportResponse:
    return service.get_monthly_report(current_user.id, month=month, year=year)


@router.get(
    "/api/reports/transactions",
    response_model=list[ReportTransactionRow],
    status_code=status.HTTP_200_OK,
)
def report_transactions(
    month: int | None = Query(default=None, ge=1, le=12),
    year: int | None = Query(default=None, ge=2000, le=2100),
    current_user: User = Depends(get_current_user),
    service: ReportService = Depends(get_report_service),
) -> list[ReportTransactionRow]:
    return service.get_report_transactions(current_user.id, month=month, year=year)
