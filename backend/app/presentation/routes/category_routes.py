"""Routes Pengelolaan Kategori Pengeluaran."""

from fastapi import APIRouter, Depends, status

from app.business_logic.services.category_service import CategoryService
from app.models.entities import User
from app.presentation.dependencies import get_category_service, get_current_user
from app.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate

router = APIRouter(prefix="/api/categories", tags=["Categories"])


@router.get("", response_model=list[CategoryResponse], status_code=status.HTTP_200_OK)
def list_categories(
    current_user: User = Depends(get_current_user),
    service: CategoryService = Depends(get_category_service),
) -> list[CategoryResponse]:
    return [CategoryResponse.model_validate(c) for c in service.list_categories(current_user.id)]


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    payload: CategoryCreate,
    current_user: User = Depends(get_current_user),
    service: CategoryService = Depends(get_category_service),
) -> CategoryResponse:
    cat = service.create_category(current_user.id, payload.name, payload.description)
    return CategoryResponse.model_validate(cat)


@router.put("/{category_id}", response_model=CategoryResponse, status_code=status.HTTP_200_OK)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    current_user: User = Depends(get_current_user),
    service: CategoryService = Depends(get_category_service),
) -> CategoryResponse:
    cat = service.update_category(current_user.id, category_id, payload.name, payload.description)
    return CategoryResponse.model_validate(cat)


@router.delete("/{category_id}", status_code=status.HTTP_200_OK)
def delete_category(
    category_id: int,
    current_user: User = Depends(get_current_user),
    service: CategoryService = Depends(get_category_service),
) -> dict:
    service.delete_category(current_user.id, category_id)
    return {"message": "Kategori berhasil dihapus."}
