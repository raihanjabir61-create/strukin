"""Service Dashboard & Laporan Periode dengan perhitungan deterministik."""

from collections import defaultdict
from decimal import Decimal

from app.business_logic.interfaces.repositories import ITransactionRepository
from app.schemas.dashboard import (
    CategoryBreakdownItem,
    DashboardSummary,
    MonthlyReportResponse,
    ReportTransactionRow,
    TrendPoint,
)


class ReportService:
    def __init__(self, transaction_repo: ITransactionRepository) -> None:
        self._transactions = transaction_repo

    def get_summary(
        self, user_id: int, month: int | None = None, year: int | None = None
    ) -> DashboardSummary:
        txs = self._transactions.list_by_user(user_id=user_id, month=month, year=year)
        count = len(txs)
        total = sum((tx.total_amount for tx in txs), Decimal("0.00")).quantize(Decimal("0.01"))
        avg = (total / count).quantize(Decimal("0.01")) if count > 0 else Decimal("0.00")
        return DashboardSummary(
            month=month,
            year=year,
            total_expense=total,
            transaction_count=count,
            average_expense=avg,
        )

    def get_category_breakdown(
        self, user_id: int, month: int | None = None, year: int | None = None
    ) -> list[CategoryBreakdownItem]:
        txs = self._transactions.list_by_user(user_id=user_id, month=month, year=year)
        grouped: dict[int, dict] = {}
        for tx in txs:
            cat_id = tx.category_id
            cat_name = tx.category.name if tx.category else f"Kategori #{cat_id}"
            if cat_id not in grouped:
                grouped[cat_id] = {
                    "category_id": cat_id,
                    "category_name": cat_name,
                    "total_amount": Decimal("0.00"),
                    "transaction_count": 0,
                }
            grouped[cat_id]["total_amount"] += tx.total_amount
            grouped[cat_id]["transaction_count"] += 1

        result = [
            CategoryBreakdownItem(
                category_id=v["category_id"],
                category_name=v["category_name"],
                total_amount=v["total_amount"].quantize(Decimal("0.01")),
                transaction_count=v["transaction_count"],
            )
            for v in grouped.values()
        ]
        result.sort(key=lambda x: x.total_amount, reverse=True)
        return result

    def get_trends(
        self, user_id: int, month: int | None = None, year: int | None = None
    ) -> list[TrendPoint]:
        txs = self._transactions.list_by_user(user_id=user_id, month=month, year=year)
        buckets: dict[str, dict] = defaultdict(lambda: {"total": Decimal("0.00"), "count": 0})
        for tx in txs:
            key = tx.transaction_date.strftime("%Y-%m-%d" if month else "%Y-%m")
            buckets[key]["total"] += tx.total_amount
            buckets[key]["count"] += 1

        return [
            TrendPoint(
                period=period,
                total_amount=buckets[period]["total"].quantize(Decimal("0.01")),
                transaction_count=buckets[period]["count"],
            )
            for period in sorted(buckets.keys())
        ]

    def get_monthly_report(self, user_id: int, month: int, year: int) -> MonthlyReportResponse:
        summary = self.get_summary(user_id=user_id, month=month, year=year)
        by_category = self.get_category_breakdown(user_id=user_id, month=month, year=year)
        txs = self._transactions.list_by_user(user_id=user_id, month=month, year=year)
        recent = [
            {
                "id": tx.id,
                "transaction_date": tx.transaction_date.isoformat(),
                "store_name": tx.store_name,
                "category_name": tx.category.name if tx.category else "-",
                "total_amount": str(tx.total_amount),
            }
            for tx in txs[:10]
        ]
        return MonthlyReportResponse(
            month=month,
            year=year,
            summary=summary,
            by_category=by_category,
            recent_transactions=recent,
        )

    def get_report_transactions(
        self, user_id: int, month: int | None = None, year: int | None = None
    ) -> list[ReportTransactionRow]:
        txs = self._transactions.list_by_user(user_id=user_id, month=month, year=year)
        return [
            ReportTransactionRow(
                id=tx.id,
                transaction_date=tx.transaction_date,
                store_name=tx.store_name,
                category_name=tx.category.name if tx.category else "-",
                total_amount=tx.total_amount,
            )
            for tx in txs
        ]
