from __future__ import annotations

from decimal import Decimal

from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, pagination, require_roles
from app.models import Product, RecordStatus, User, UserRole
from app.schemas.common import Message, Page, PaginationParams
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate
from app.services.files import FileService
from app.services.products import ProductService


router = APIRouter(prefix="/products", tags=["Products"])


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.admin, UserRole.staff)),
) -> Product:
    return ProductService(db).create(payload, current_user)


@router.get("", response_model=Page[ProductRead])
def list_products(
    q: str | None = Query(default=None, description="Search by product name or SKU"),
    category_id: int | None = None,
    min_price: Decimal | None = Query(default=None, ge=0),
    max_price: Decimal | None = Query(default=None, ge=0),
    status_filter: RecordStatus | None = Query(default=None, alias="status"),
    page: PaginationParams = Depends(pagination),
    db: Session = Depends(get_db),
) -> Page[ProductRead]:
    items, total = ProductService(db).list(
        q,
        category_id,
        min_price,
        max_price,
        status_filter,
        page.offset,
        page.page_size,
    )
    return Page(items=items, total=total, page=page.page, page_size=page.page_size)


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, db: Session = Depends(get_db)) -> Product:
    return ProductService(db).get(product_id)


@router.put("/{product_id}", response_model=ProductRead)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin, UserRole.staff)),
) -> Product:
    return ProductService(db).update(product_id, payload)


@router.post("/{product_id}/image", response_model=ProductRead)
def upload_product_image(
    product_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.admin, UserRole.staff)),
) -> Product:
    product = ProductService(db).get(product_id)
    updated = FileService(db).attach_product_image(product, file, current_user)
    return ProductService(db).get(updated.id)


@router.delete("/{product_id}", response_model=Message)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin, UserRole.staff)),
) -> Message:
    ProductService(db).delete(product_id)
    return Message(detail="Product marked inactive successfully")

