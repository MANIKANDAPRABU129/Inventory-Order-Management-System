from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Payment
from app.repositories.base import BaseRepository


class PaymentRepository(BaseRepository[Payment]):
    def __init__(self, db: Session):
        super().__init__(Payment, db)

    def get_by_order_id(self, order_id: int) -> Payment | None:
        return self.db.scalar(select(Payment).where(Payment.order_id == order_id))

