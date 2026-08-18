from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, pagination, require_roles
from app.models import RecordStatus, User, UserRole
from app.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from app.schemas.common import Message, Page, PaginationParams
from app.services.categories import CategoryService


router = APIRouter(prefix="/categories", tags=["Categories"])


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(
    payload: CategoryCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin)),
) -> CategoryRead:
    return CategoryService(db).create(payload)


@router.get("", response_model=Page[CategoryRead])
def list_categories(
    q: str | None = Query(default=None, description="Search by category name"),
    status_filter: RecordStatus | None = Query(default=None, alias="status"),
    page: PaginationParams = Depends(pagination),
    db: Session = Depends(get_db),
) -> Page[CategoryRead]:
    items, total = CategoryService(db).list(q, status_filter, page.offset, page.page_size)
    return Page(items=items, total=total, page=page.page, page_size=page.page_size)


@router.get("/{category_id}", response_model=CategoryRead)
def get_category(category_id: int, db: Session = Depends(get_db)) -> CategoryRead:
    return CategoryService(db).get(category_id)


@router.put("/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin)),
) -> CategoryRead:
    return CategoryService(db).update(category_id, payload)


@router.delete("/{category_id}", response_model=Message)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin)),
) -> Message:
    CategoryService(db).delete(category_id)
    return Message(detail="Category deleted successfully")

