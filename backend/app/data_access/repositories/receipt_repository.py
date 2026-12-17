"""Repository SQLAlchemy untuk entitas Receipt."""

from typing import Any
from sqlalchemy.orm import Session

from app.business_logic.interfaces.repositories import IReceiptRepository
from app.models.entities import Receipt


class SQLAlchemyReceiptRepository(IReceiptRepository):
    def __init__(self, db: Session) -> None:
        self._db = db

    def create(self, **kwargs: Any) -> Receipt:
        receipt = Receipt(**kwargs)
        self._db.add(receipt)
        self._db.commit()
        self._db.refresh(receipt)
        return receipt

    def get_by_id(self, receipt_id: int) -> Receipt | None:
        return self._db.query(Receipt).filter(Receipt.id == receipt_id).first()

    def list_by_user(self, user_id: int) -> list[Receipt]:
        return (
            self._db.query(Receipt)
            .filter(Receipt.user_id == user_id)
            .order_by(Receipt.created_at.desc())
            .all()
        )

    def update(self, receipt: Receipt, **kwargs: Any) -> Receipt:
        for key, value in kwargs.items():
            setattr(receipt, key, value)
        self._db.commit()
        self._db.refresh(receipt)
        return receipt

    def delete(self, receipt: Receipt) -> None:
        self._db.delete(receipt)
        self._db.commit()
