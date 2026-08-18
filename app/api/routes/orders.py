from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db, pagination, require_roles
from app.models import Order, OrderStatus, User, UserRole
from app.schemas.common import Page, PaginationParams
from app.schemas.order import OrderCreate, OrderRead
from app.services.orders import OrderService


router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def create_order(
    payload: OrderCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.customer)),
) -> Order:
    return OrderService(db).create(payload, current_user, background_tasks)


@router.get("", response_model=Page[OrderRead])
def list_orders(
    status_filter: OrderStatus | None = Query(default=None, alias="status"),
    customer_id: int | None = Query(default=None),
    page: PaginationParams = Depends(pagination),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Page[OrderRead]:
    items, total = OrderService(db).list(
        current_user,
        status_filter,
        page.offset,
        page.page_size,
        customer_id,
    )
    return Page(items=items, total=total, page=page.page, page_size=page.page_size)


@router.get("/{order_id}", response_model=OrderRead)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Order:
    return OrderService(db).get(order_id, current_user)


@router.put("/{order_id}/confirm", response_model=OrderRead)
def confirm_order(
    order_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.admin, UserRole.staff)),
) -> Order:
    return OrderService(db).transition(order_id, OrderStatus.confirmed, current_user, background_tasks)


@router.put("/{order_id}/ship", response_model=OrderRead)
def ship_order(
    order_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.admin, UserRole.staff)),
) -> Order:
    return OrderService(db).transition(order_id, OrderStatus.shipped, current_user, background_tasks)


@router.put("/{order_id}/deliver", response_model=OrderRead)
def deliver_order(
    order_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.admin, UserRole.staff)),
) -> Order:
    return OrderService(db).transition(order_id, OrderStatus.delivered, current_user, background_tasks)


@router.put("/{order_id}/cancel", response_model=OrderRead)
def cancel_order(
    order_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Order:
    service = OrderService(db)
    if current_user.role == UserRole.customer:
        return service.customer_cancel(order_id, current_user, background_tasks)
    if current_user.role in {UserRole.admin, UserRole.staff}:
        return service.transition(order_id, OrderStatus.cancelled, current_user, background_tasks)
    return service.customer_cancel(order_id, current_user, background_tasks)

