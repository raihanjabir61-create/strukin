"""Interface abstraksi Repository untuk Data Access Layer (Materi 2 & 4)."""

from abc import ABC, abstractmethod
from typing import Any


class IUserRepository(ABC):
    @abstractmethod
    def create(self, name: str, email: str, password_hash: str) -> Any:
        pass

    @abstractmethod
    def get_by_email(self, email: str) -> Any:
        pass

    @abstractmethod
    def get_by_id(self, user_id: int) -> Any:
        pass


class ICategoryRepository(ABC):
    @abstractmethod
    def list_for_user(self, user_id: int) -> list[Any]:
        pass

    @abstractmethod
    def get_by_id(self, category_id: int) -> Any:
        pass

    @abstractmethod
    def create(self, user_id: int | None, name: str, description: str | None) -> Any:
        pass

    @abstractmethod
    def update(self, category: Any, name: str, description: str | None) -> Any:
        pass

    @abstractmethod
    def delete(self, category: Any) -> None:
        pass

    @abstractmethod
    def is_in_use(self, category_id: int) -> bool:
        pass


class IReceiptRepository(ABC):
    @abstractmethod
    def create(self, **kwargs: Any) -> Any:
        pass

    @abstractmethod
    def get_by_id(self, receipt_id: int) -> Any:
        pass

    @abstractmethod
    def list_by_user(self, user_id: int) -> list[Any]:
        pass

    @abstractmethod
    def update(self, receipt: Any, **kwargs: Any) -> Any:
        pass

    @abstractmethod
    def delete(self, receipt: Any) -> None:
        pass


class ITransactionRepository(ABC):
    @abstractmethod
    def create(self, transaction: Any) -> Any:
        pass

    @abstractmethod
    def get_by_id(self, transaction_id: int) -> Any:
        pass

    @abstractmethod
    def list_by_user(
        self,
        user_id: int,
        month: int | None = None,
        year: int | None = None,
        category_id: int | None = None,
    ) -> list[Any]:
        pass

    @abstractmethod
    def update(self, transaction: Any) -> Any:
        pass

    @abstractmethod
    def delete(self, transaction: Any) -> None:
        pass


class IAuditLogRepository(ABC):
    @abstractmethod
    def create(self, **kwargs: Any) -> Any:
        pass

    @abstractmethod
    def list_recent(self, user_id: int | None = None, limit: int = 50) -> list[Any]:
        pass
