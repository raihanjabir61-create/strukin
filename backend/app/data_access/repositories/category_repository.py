"""Repository SQLAlchemy untuk entitas Category."""

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.business_logic.interfaces.repositories import ICategoryRepository
from app.models.entities import Category, Transaction


class SQLAlchemyCategoryRepository(ICategoryRepository):
    def __init__(self, db: Session) -> None:
        self._db = db

    def list_for_user(self, user_id: int) -> list[Category]:
        return (
            self._db.query(Category)
            .filter(or_(Category.user_id.is_(None), Category.user_id == user_id))
            .order_by(Category.id.asc())
            .all()
        )

    def get_by_id(self, category_id: int) -> Category | None:
        return self._db.query(Category).filter(Category.id == category_id).first()

    def create(self, user_id: int | None, name: str, description: str | None) -> Category:
        category = Category(user_id=user_id, name=name, description=description)
        self._db.add(category)
        self._db.commit()
        self._db.refresh(category)
        return category

    def update(self, category: Category, name: str, description: str | None) -> Category:
        category.name = name
        category.description = description
        self._db.commit()
        self._db.refresh(category)
        return category

    def delete(self, category: Category) -> None:
        self._db.delete(category)
        self._db.commit()

    def is_in_use(self, category_id: int) -> bool:
        return (
            self._db.query(Transaction.id)
            .filter(Transaction.category_id == category_id)
            .first()
            is not None
        )
