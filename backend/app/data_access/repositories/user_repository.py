"""Repository SQLAlchemy untuk entitas User."""

from sqlalchemy.orm import Session

from app.business_logic.interfaces.repositories import IUserRepository
from app.models.entities import User


class SQLAlchemyUserRepository(IUserRepository):
    def __init__(self, db: Session) -> None:
        self._db = db

    def create(self, name: str, email: str, password_hash: str) -> User:
        user = User(name=name, email=email, password_hash=password_hash)
        self._db.add(user)
        self._db.commit()
        self._db.refresh(user)
        return user

    def get_by_email(self, email: str) -> User | None:
        return self._db.query(User).filter(User.email == email).first()

    def get_by_id(self, user_id: int) -> User | None:
        return self._db.query(User).filter(User.id == user_id).first()
