from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class InventoryCreate(BaseModel):
    product_id: int
    current_stock: int = Field(default=0, ge=0)
    minimum_stock_level: int = Field(default=0, ge=0)
    maximum_stock_level: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validate_levels(self) -> "InventoryCreate":
        if self.maximum_stock_level and self.maximum_stock_level < self.minimum_stock_level:
            raise ValueError("maximum_stock_level must be greater than or equal to minimum_stock_level")
        if self.maximum_stock_level and self.current_stock > self.maximum_stock_level:
            raise ValueError("current_stock cannot exceed maximum_stock_level")
        return self


class InventoryUpdate(BaseModel):
    current_stock: int | None = Field(default=None, ge=0)
    minimum_stock_level: int | None = Field(default=None, ge=0)
    maximum_stock_level: int | None = Field(default=None, ge=0)


class StockAdjustment(BaseModel):
    quantity: int = Field(gt=0)


class InventoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    current_stock: int
    minimum_stock_level: int
    maximum_stock_level: int
    last_updated_at: datetime

