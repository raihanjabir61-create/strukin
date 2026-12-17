"""Service pengelolaan kategori pengeluaran."""

from app.business_logic.exceptions import (
    AuthorizationError,
    CategoryInUseError,
    CategoryNotFoundError,
)
from app.business_logic.interfaces.repositories import ICategoryRepository
from app.models.entities import Category


class CategoryService:
    def __init__(self, category_repo: ICategoryRepository) -> None:
        self._categories = category_repo

    def list_categories(self, user_id: int) -> list[Category]:
        return self._categories.list_for_user(user_id)

    def create_category(self, user_id: int, name: str, description: str | None) -> Category:
        return self._categories.create(user_id=user_id, name=name.strip(), description=description)

    def update_category(
        self, user_id: int, category_id: int, name: str, description: str | None
    ) -> Category:
        category = self._categories.get_by_id(category_id)
        if not category:
            raise CategoryNotFoundError()
        if category.user_id is None or category.user_id != user_id:
            raise AuthorizationError("Kategori bawaan sistem atau milik pengguna lain tidak dapat diubah.")
        return self._categories.update(category, name=name.strip(), description=description)

    def delete_category(self, user_id: int, category_id: int) -> None:
        category = self._categories.get_by_id(category_id)
        if not category:
            raise CategoryNotFoundError()
        if category.user_id is None or category.user_id != user_id:
            raise AuthorizationError("Kategori bawaan sistem atau milik pengguna lain tidak dapat dihapus.")
        if self._categories.is_in_use(category_id):
            raise CategoryInUseError()
        self._categories.delete(category)
