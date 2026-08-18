from __future__ import annotations

from fastapi import BackgroundTasks, HTTPException, status
from sqlalchemy.orm import Session

from app.models import Inventory, NotificationType, Product
from app.repositories.inventory import InventoryRepository
from app.schemas.inventory import InventoryCreate, InventoryUpdate
from app.services.notifications import NotificationService


class InventoryService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = InventoryRepository(db)

    def _notify_if_low(
        self, inventory: Inventory, background_tasks: BackgroundTasks | None = None
    ) -> None:
        if inventory.current_stock <= inventory.minimum_stock_level:
            NotificationService(self.db).create(
                user_id=None,
                title="Low stock alert",
                message=f"{inventory.product.name} stock is below the minimum level",
                notification_type=NotificationType.low_stock,
                background_tasks=background_tasks,
                payload={"product_id": inventory.product_id, "current_stock": inventory.current_stock},
            )

    def create(
        self, payload: InventoryCreate, background_tasks: BackgroundTasks | None = None
    ) -> Inventory:
        product = self.db.get(Product, payload.product_id)
        if product is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        if self.repo.get_by_product_id(payload.product_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Inventory already exists for this product",
            )

        inventory = Inventory(**payload.model_dump())
        product.stock_quantity = payload.current_stock
        self.db.add(inventory)
        self.db.flush()
        self._notify_if_low(inventory, background_tasks)
        self.db.commit()
        self.db.refresh(inventory)
        return inventory

    def list(self, offset: int, limit: int) -> tuple[list[Inventory], int]:
        return self.repo.list_all(offset, limit)

    def get_by_product(self, product_id: int) -> Inventory:
        inventory = self.repo.get_by_product_id(product_id)
        if inventory is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inventory not found")
        return inventory

    def update(
        self,
        product_id: int,
        payload: InventoryUpdate,
        background_tasks: BackgroundTasks | None = None,
    ) -> Inventory:
        inventory = self.get_by_product(product_id)
        data = payload.model_dump(exclude_unset=True)
        next_current = data.get("current_stock", inventory.current_stock)
        next_minimum = data.get("minimum_stock_level", inventory.minimum_stock_level)
        next_maximum = data.get("maximum_stock_level", inventory.maximum_stock_level)

        if next_maximum and next_maximum < next_minimum:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum stock level must be greater than or equal to minimum stock level",
            )
        if next_maximum and next_current > next_maximum:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current stock cannot exceed maximum stock level",
            )

        for key, value in data.items():
            setattr(inventory, key, value)
        inventory.product.stock_quantity = inventory.current_stock
        self.db.flush()
        self._notify_if_low(inventory, background_tasks)
        self.db.commit()
        self.db.refresh(inventory)
        return inventory

    def add_stock(
        self,
        product_id: int,
        quantity: int,
        background_tasks: BackgroundTasks | None = None,
    ) -> Inventory:
        inventory = self.get_by_product(product_id)
        next_stock = inventory.current_stock + quantity
        if inventory.maximum_stock_level and next_stock > inventory.maximum_stock_level:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Stock cannot exceed maximum stock level",
            )
        inventory.current_stock = next_stock
        inventory.product.stock_quantity = next_stock
        self.db.flush()
        self._notify_if_low(inventory, background_tasks)
        self.db.commit()
        self.db.refresh(inventory)
        return inventory

    def remove_stock(
        self,
        product_id: int,
        quantity: int,
        background_tasks: BackgroundTasks | None = None,
    ) -> Inventory:
        inventory = self.get_by_product(product_id)
        if inventory.current_stock - quantity < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Stock quantity cannot become negative",
            )
        inventory.current_stock -= quantity
        inventory.product.stock_quantity = inventory.current_stock
        self.db.flush()
        self._notify_if_low(inventory, background_tasks)
        self.db.commit()
        self.db.refresh(inventory)
        return inventory

    def low_stock(self, offset: int, limit: int) -> tuple[list[Inventory], int]:
        return self.repo.low_stock(offset, limit)

