from __future__ import annotations

from datetime import date, datetime, time, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Order, OrderStatus
from app.repositories.base import BaseRepository


class OrderRepository(BaseRepository[Order]):
    def __init__(self, db: Session):
        super().__init__(Order, db)

    def get_with_items(self, order_id: int) -> Order | None:
        return self.db.scalar(select(Order).options(selectinload(Order.items)).where(Order.id == order_id))

    def list_orders(
        self,
        customer_id: int | None,
        status: OrderStatus | None,
        offset: int,
        limit: int,
    ) -> tuple[list[Order], int]:
        statement = select(Order).options(selectinload(Order.items))
        if customer_id:
            statement = statement.where(Order.customer_id == customer_id)
        if status:
            statement = statement.where(Order.status == status)
        total = self.count(statement)
        items = self.db.scalars(statement.order_by(Order.order_date.desc()).offset(offset).limit(limit)).all()
        return list(items), total

    def count_by_status(self, status: OrderStatus, customer_id: int | None = None) -> int:
        statement = select(func.count(Order.id)).where(Order.status == status)
        if customer_id:
            statement = statement.where(Order.customer_id == customer_id)
        return self.db.scalar(statement) or 0

    def count_all(self, customer_id: int | None = None) -> int:
        statement = select(func.count(Order.id))
        if customer_id:
            statement = statement.where(Order.customer_id == customer_id)
        return self.db.scalar(statement) or 0

    def count_today(self) -> int:
        today = date.today()
        start = datetime.combine(today, time.min, tzinfo=timezone.utc)
        end = datetime.combine(today, time.max, tzinfo=timezone.utc)
        return self.db.scalar(select(func.count(Order.id)).where(Order.order_date.between(start, end))) or 0

