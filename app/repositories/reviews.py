from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Review
from app.repositories.base import BaseRepository


class ReviewRepository(BaseRepository[Review]):
    def __init__(self, db: Session):
        super().__init__(Review, db)

    def get_duplicate(self, customer_id: int, product_id: int, order_id: int) -> Review | None:
        return self.db.scalar(
            select(Review).where(
                Review.customer_id == customer_id,
                Review.product_id == product_id,
                Review.order_id == order_id,
            )
        )

    def for_product(self, product_id: int) -> list[Review]:
        return list(
            self.db.scalars(
                select(Review).where(Review.product_id == product_id).order_by(Review.created_at.desc())
            ).all()
        )

    def average_rating(self, product_id: int) -> float:
        value = self.db.scalar(select(func.avg(Review.rating)).where(Review.product_id == product_id))
        return round(float(value or 0), 2)

