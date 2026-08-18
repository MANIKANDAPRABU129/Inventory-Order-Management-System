from __future__ import annotations

from datetime import date, datetime, time, timezone
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    Category,
    Inventory,
    Order,
    OrderStatus,
    Payment,
    PaymentStatus,
    Product,
    User,
    UserRole,
)
from app.schemas.dashboard import AdminDashboard, CustomerDashboard, StaffDashboard


class DashboardService:
    def __init__(self, db: Session):
        self.db = db

    def _count_orders(self, status: OrderStatus | None = None, customer_id: int | None = None) -> int:
        statement = select(func.count(Order.id))
        if status:
            statement = statement.where(Order.status == status)
        if customer_id:
            statement = statement.where(Order.customer_id == customer_id)
        return self.db.scalar(statement) or 0

    def _low_stock_count(self) -> int:
        return (
            self.db.scalar(
                select(func.count(Inventory.id)).where(
                    Inventory.current_stock <= Inventory.minimum_stock_level
                )
            )
            or 0
        )

    def _revenue(self, customer_id: int | None = None) -> Decimal:
        statement = select(func.coalesce(func.sum(Payment.amount), 0)).where(Payment.status == PaymentStatus.paid)
        if customer_id:
            statement = statement.join(Order, Payment.order_id == Order.id).where(Order.customer_id == customer_id)
        return Decimal(str(self.db.scalar(statement) or 0))

    def admin(self) -> AdminDashboard:
        return AdminDashboard(
            total_customers=self.db.scalar(select(func.count(User.id)).where(User.role == UserRole.customer)) or 0,
            total_staff=self.db.scalar(select(func.count(User.id)).where(User.role == UserRole.staff)) or 0,
            total_products=self.db.scalar(select(func.count(Product.id))) or 0,
            total_categories=self.db.scalar(select(func.count(Category.id))) or 0,
            total_orders=self._count_orders(),
            pending_orders=self._count_orders(OrderStatus.pending),
            completed_orders=self._count_orders(OrderStatus.delivered),
            cancelled_orders=self._count_orders(OrderStatus.cancelled),
            low_stock_products=self._low_stock_count(),
            total_revenue=self._revenue(),
        )

    def staff(self) -> StaffDashboard:
        today = date.today()
        start = datetime.combine(today, time.min, tzinfo=timezone.utc)
        end = datetime.combine(today, time.max, tzinfo=timezone.utc)
        todays_orders = self.db.scalar(select(func.count(Order.id)).where(Order.order_date.between(start, end))) or 0
        return StaffDashboard(
            total_products=self.db.scalar(select(func.count(Product.id))) or 0,
            low_stock_products=self._low_stock_count(),
            todays_orders=todays_orders,
            pending_orders=self._count_orders(OrderStatus.pending),
            completed_orders=self._count_orders(OrderStatus.delivered),
        )

    def customer(self, user: User) -> CustomerDashboard:
        return CustomerDashboard(
            total_orders=self._count_orders(customer_id=user.id),
            pending_orders=self._count_orders(OrderStatus.pending, user.id),
            completed_orders=self._count_orders(OrderStatus.delivered, user.id),
            cancelled_orders=self._count_orders(OrderStatus.cancelled, user.id),
            total_amount_spent=self._revenue(user.id),
        )

