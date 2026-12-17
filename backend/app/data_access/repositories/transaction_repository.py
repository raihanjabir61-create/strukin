"""Repository SQLAlchemy untuk entitas Transaction & TransactionItem."""

from sqlalchemy import extract
from sqlalchemy.orm import Session, joinedload

from app.business_logic.interfaces.repositories import ITransactionRepository
from app.models.entities import Transaction


class SQLAlchemyTransactionRepository(ITransactionRepository):
    def __init__(self, db: Session) -> None:
        self._db = db

    def create(self, transaction: Transaction) -> Transaction:
        self._db.add(transaction)
        self._db.commit()
        self._db.refresh(transaction)
        return transaction

    def get_by_id(self, transaction_id: int) -> Transaction | None:
        return (
            self._db.query(Transaction)
            .options(joinedload(Transaction.items), joinedload(Transaction.category))
            .filter(Transaction.id == transaction_id)
            .first()
        )

    def list_by_user(
        self,
        user_id: int,
        month: int | None = None,
        year: int | None = None,
        category_id: int | None = None,
    ) -> list[Transaction]:
        query = (
            self._db.query(Transaction)
            .options(joinedload(Transaction.items), joinedload(Transaction.category))
            .filter(Transaction.user_id == user_id)
        )
        if month is not None:
            query = query.filter(extract("month", Transaction.transaction_date) == month)
        if year is not None:
            query = query.filter(extract("year", Transaction.transaction_date) == year)
        if category_id is not None:
            query = query.filter(Transaction.category_id == category_id)
        return query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc()).all()

    def update(self, transaction: Transaction) -> Transaction:
        self._db.commit()
        self._db.refresh(transaction)
        return transaction

    def delete(self, transaction: Transaction) -> None:
        self._db.delete(transaction)
        self._db.commit()
