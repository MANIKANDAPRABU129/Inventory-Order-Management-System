from __future__ import annotations

from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Product, RecordStatus
from app.repositories.base import BaseRepository


class ProductRepository(BaseRepository[Product]):
    def __init__(self, db: Session):
        super().__init__(Product, db)

    def get_with_details(self, product_id: int) -> Product | None:
        return self.db.scalar(
            select(Product)
            .options(selectinload(Product.category), selectinload(Product.image))
            .where(Product.id == product_id)
        )

    def get_by_sku(self, sku: str) -> Product | None:
        return self.db.scalar(select(Product).where(func.lower(Product.sku) == sku.lower()))

    def search(
        self,
        query: str | None,
        category_id: int | None,
        min_price: Decimal | None,
        max_price: Decimal | None,
        status: RecordStatus | None,
        offset: int,
        limit: int,
    ) -> tuple[list[Product], int]:
        statement = select(Product).options(selectinload(Product.category), selectinload(Product.image))
        if query:
            like = f"%{query.lower()}%"
            statement = statement.where(
                func.lower(Product.name).like(like) | func.lower(Product.sku).like(like)
            )
        if category_id:
            statement = statement.where(Product.category_id == category_id)
        if min_price is not None:
            statement = statement.where(Product.price >= min_price)
        if max_price is not None:
            statement = statement.where(Product.price <= max_price)
        if status:
            statement = statement.where(Product.status == status)
        total = self.count(statement)
        items = self.db.scalars(statement.order_by(Product.name).offset(offset).limit(limit)).all()
        return list(items), total

