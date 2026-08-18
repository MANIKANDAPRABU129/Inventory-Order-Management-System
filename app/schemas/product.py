from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import RecordStatus
from app.schemas.category import CategoryRead
from app.schemas.file import FileAssetRead


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    description: str | None = None
    category_id: int
    price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    sku: str = Field(min_length=2, max_length=80)
    stock_quantity: int = Field(default=0, ge=0)
    minimum_stock_level: int = Field(default=0, ge=0)
    maximum_stock_level: int = Field(default=0, ge=0)
    status: RecordStatus = RecordStatus.active

    @model_validator(mode="after")
    def validate_stock_levels(self) -> "ProductCreate":
        if self.maximum_stock_level and self.maximum_stock_level < self.minimum_stock_level:
            raise ValueError("maximum_stock_level must be greater than or equal to minimum_stock_level")
        if self.maximum_stock_level and self.stock_quantity > self.maximum_stock_level:
            raise ValueError("stock_quantity cannot exceed maximum_stock_level")
        return self


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)
    description: str | None = None
    category_id: int | None = None
    price: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    sku: str | None = Field(default=None, min_length=2, max_length=80)
    status: RecordStatus | None = None


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None = None
    category_id: int
    category: CategoryRead | None = None
    price: Decimal
    sku: str
    stock_quantity: int
    status: RecordStatus
    image: FileAssetRead | None = None
    average_rating: float | None = None
    created_at: datetime
    updated_at: datetime

