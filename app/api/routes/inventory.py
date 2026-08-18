from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, pagination, require_roles
from app.models import Inventory, User, UserRole
from app.schemas.common import Page, PaginationParams
from app.schemas.inventory import InventoryCreate, InventoryRead, InventoryUpdate, StockAdjustment
from app.services.inventory import InventoryService


router = APIRouter(
    prefix="/inventory",
    tags=["Inventory"],
    dependencies=[Depends(require_roles(UserRole.admin, UserRole.staff))],
)


@router.post("", response_model=InventoryRead, status_code=status.HTTP_201_CREATED)
def create_inventory(
    payload: InventoryCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> Inventory:
    return InventoryService(db).create(payload, background_tasks)


@router.get("", response_model=Page[InventoryRead])
def list_inventory(
    page: PaginationParams = Depends(pagination),
    db: Session = Depends(get_db),
) -> Page[InventoryRead]:
    items, total = InventoryService(db).list(page.offset, page.page_size)
    return Page(items=items, total=total, page=page.page, page_size=page.page_size)


@router.get("/low-stock", response_model=Page[InventoryRead])
def low_stock(
    page: PaginationParams = Depends(pagination),
    db: Session = Depends(get_db),
) -> Page[InventoryRead]:
    items, total = InventoryService(db).low_stock(page.offset, page.page_size)
    return Page(items=items, total=total, page=page.page, page_size=page.page_size)


@router.get("/{product_id}", response_model=InventoryRead)
def get_inventory(product_id: int, db: Session = Depends(get_db)) -> Inventory:
    return InventoryService(db).get_by_product(product_id)


@router.put("/{product_id}", response_model=InventoryRead)
def update_inventory(
    product_id: int,
    payload: InventoryUpdate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> Inventory:
    return InventoryService(db).update(product_id, payload, background_tasks)


@router.post("/{product_id}/add-stock", response_model=InventoryRead)
def add_stock(
    product_id: int,
    payload: StockAdjustment,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> Inventory:
    return InventoryService(db).add_stock(product_id, payload.quantity, background_tasks)


@router.post("/{product_id}/remove-stock", response_model=InventoryRead)
def remove_stock(
    product_id: int,
    payload: StockAdjustment,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> Inventory:
    return InventoryService(db).remove_stock(product_id, payload.quantity, background_tasks)

