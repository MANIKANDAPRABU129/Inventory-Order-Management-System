from __future__ import annotations

from collections import Counter
from decimal import Decimal

from fastapi import BackgroundTasks, HTTPException, status
from sqlalchemy.orm import Session

from app.models import (
    Inventory,
    NotificationType,
    Order,
    OrderItem,
    OrderStatus,
    Product,
    RecordStatus,
    User,
)
from app.repositories.orders import OrderRepository
from app.schemas.order import OrderCreate
from app.services.notifications import NotificationService


VALID_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.pending: {OrderStatus.confirmed, OrderStatus.cancelled},
    OrderStatus.confirmed: {OrderStatus.shipped, OrderStatus.cancelled},
    OrderStatus.shipped: {OrderStatus.delivered},
    OrderStatus.delivered: set(),
    OrderStatus.cancelled: set(),
}


NOTIFICATION_BY_STATUS: dict[OrderStatus, NotificationType] = {
    OrderStatus.confirmed: NotificationType.order_confirmed,
    OrderStatus.shipped: NotificationType.order_shipped,
    OrderStatus.delivered: NotificationType.order_delivered,
    OrderStatus.cancelled: NotificationType.order_cancelled,
}


class OrderService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = OrderRepository(db)

    def create(
        self,
        payload: OrderCreate,
        customer: User,
        background_tasks: BackgroundTasks | None = None,
    ) -> Order:
        requested = Counter({item.product_id: 0 for item in payload.items})
        for item in payload.items:
            requested[item.product_id] += item.quantity

        order = Order(customer_id=customer.id, status=OrderStatus.pending, total_amount=Decimal("0.00"))
        self.db.add(order)
        self.db.flush()

        total = Decimal("0.00")
        for product_id, quantity in requested.items():
            product = self.db.get(Product, product_id)
            if product is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product {product_id} not found")
            if product.status != RecordStatus.active:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Product {product_id} is not active",
                )
            inventory = product.inventory or self.db.query(Inventory).filter_by(product_id=product_id).first()
            if inventory is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Product {product_id} has no inventory record",
                )
            if inventory.current_stock < quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Insufficient stock for product {product_id}",
                )

            inventory.current_stock -= quantity
            product.stock_quantity = inventory.current_stock
            subtotal = product.price * quantity
            total += subtotal
            self.db.add(
                OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity,
                    unit_price=product.price,
                    subtotal=subtotal,
                )
            )

        order.total_amount = total
        NotificationService(self.db).create(
            user_id=customer.id,
            title="Order created",
            message=f"Order #{order.id} has been created",
            notification_type=NotificationType.order_created,
            background_tasks=background_tasks,
            payload={"order_id": order.id},
        )
        self.db.commit()
        self.db.refresh(order)
        return self.get(order.id, customer)

    def list(
        self,
        user: User,
        status_filter: OrderStatus | None,
        offset: int,
        limit: int,
        customer_id: int | None = None,
    ) -> tuple[list[Order], int]:
        from app.models import UserRole

        scoped_customer_id = user.id if user.role == UserRole.customer else customer_id
        return self.repo.list_orders(scoped_customer_id, status_filter, offset, limit)

    def get(self, order_id: int, user: User | None = None) -> Order:
        order = self.repo.get_with_items(order_id)
        if order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        if user is not None:
            from app.models import UserRole

            if user.role == UserRole.customer and order.customer_id != user.id:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Order not accessible")
        return order

    def transition(
        self,
        order_id: int,
        next_status: OrderStatus,
        user: User,
        background_tasks: BackgroundTasks | None = None,
    ) -> Order:
        order = self.get(order_id, user)
        allowed = VALID_TRANSITIONS[order.status]
        if next_status not in allowed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot move order from {order.status.value} to {next_status.value}",
            )

        if next_status == OrderStatus.cancelled:
            self._restore_stock(order)

        order.status = next_status
        notification_type = NOTIFICATION_BY_STATUS[next_status]
        NotificationService(self.db).create(
            user_id=order.customer_id,
            title=f"Order {next_status.value}",
            message=f"Order #{order.id} is now {next_status.value}",
            notification_type=notification_type,
            background_tasks=background_tasks,
            payload={"order_id": order.id, "status": next_status.value},
        )
        self.db.commit()
        self.db.refresh(order)
        return self.get(order.id, user)

    def customer_cancel(
        self,
        order_id: int,
        customer: User,
        background_tasks: BackgroundTasks | None = None,
    ) -> Order:
        order = self.get(order_id, customer)
        if order.status != OrderStatus.pending:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Customers can cancel only pending orders",
            )
        return self.transition(order_id, OrderStatus.cancelled, customer, background_tasks)

    def _restore_stock(self, order: Order) -> None:
        for item in order.items:
            inventory = item.product.inventory
            if inventory is None:
                continue
            inventory.current_stock += item.quantity
            item.product.stock_quantity = inventory.current_stock

