from __future__ import annotations

from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Category, Inventory, Product, RecordStatus, Review, User
from app.repositories.products import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = ProductRepository(db)

    def _attach_average_rating(self, product: Product) -> Product:
        average = self.db.scalar(select(func.avg(Review.rating)).where(Review.product_id == product.id))
        setattr(product, "average_rating", round(float(average or 0), 2))
        return product

    def create(self, payload: ProductCreate, user: User) -> Product:
        category = self.db.get(Category, payload.category_id)
        if category is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        if self.repo.get_by_sku(payload.sku):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="SKU already exists")

        product = Product(
            name=payload.name,
            description=payload.description,
            category_id=payload.category_id,
            price=payload.price,
            sku=payload.sku,
            stock_quantity=payload.stock_quantity,
            status=payload.status,
            created_by_id=user.id,
        )
        self.db.add(product)
        self.db.flush()
        inventory = Inventory(
            product_id=product.id,
            current_stock=payload.stock_quantity,
            minimum_stock_level=payload.minimum_stock_level,
            maximum_stock_level=payload.maximum_stock_level,
        )
        self.db.add(inventory)
        self.db.commit()
        self.db.refresh(product)
        return self._attach_average_rating(product)

    def list(
        self,
        query: str | None,
        category_id: int | None,
        min_price: Decimal | None,
        max_price: Decimal | None,
        status_filter: RecordStatus | None,
        offset: int,
        limit: int,
    ) -> tuple[list[Product], int]:
        products, total = self.repo.search(
            query, category_id, min_price, max_price, status_filter, offset, limit
        )
        return [self._attach_average_rating(product) for product in products], total

    def get(self, product_id: int) -> Product:
        product = self.repo.get_with_details(product_id)
        if product is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        return self._attach_average_rating(product)

    def update(self, product_id: int, payload: ProductUpdate) -> Product:
        product = self.get(product_id)
        data = payload.model_dump(exclude_unset=True)
        if "category_id" in data and data["category_id"] is not None:
            if self.db.get(Category, data["category_id"]) is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        if "sku" in data and data["sku"]:
            existing = self.repo.get_by_sku(data["sku"])
            if existing and existing.id != product.id:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="SKU already exists")
        for key, value in data.items():
            setattr(product, key, value)
        self.db.commit()
        self.db.refresh(product)
        return self._attach_average_rating(product)

    def delete(self, product_id: int) -> None:
        product = self.get(product_id)
        product.status = RecordStatus.inactive
        self.db.commit()

