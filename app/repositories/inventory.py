from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Inventory
from app.repositories.base import BaseRepository


class InventoryRepository(BaseRepository[Inventory]):
    def __init__(self, db: Session):
        super().__init__(Inventory, db)

    def get_by_product_id(self, product_id: int) -> Inventory | None:
        return self.db.scalar(select(Inventory).where(Inventory.product_id == product_id))

    def list_all(self, offset: int, limit: int) -> tuple[list[Inventory], int]:
        statement = select(Inventory).options(selectinload(Inventory.product))
        total = self.count(statement)
        items = self.db.scalars(statement.order_by(Inventory.product_id).offset(offset).limit(limit)).all()
        return list(items), total

    def low_stock(self, offset: int = 0, limit: int = 100) -> tuple[list[Inventory], int]:
        statement = (
            select(Inventory)
            .options(selectinload(Inventory.product))
            .where(Inventory.current_stock <= Inventory.minimum_stock_level)
        )
        total = self.count(statement)
        items = self.db.scalars(statement.order_by(Inventory.current_stock).offset(offset).limit(limit)).all()
        return list(items), total

