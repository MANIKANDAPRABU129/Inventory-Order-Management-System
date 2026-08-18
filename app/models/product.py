from __future__ import annotations

from decimal import Decimal

from sqlalchemy import DECIMAL, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.models.enums import RecordStatus


class Product(Base, TimestampMixin):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(180), index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), index=True)
    price: Mapped[Decimal] = mapped_column(DECIMAL(12, 2))
    sku: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    stock_quantity: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[RecordStatus] = mapped_column(
        Enum(RecordStatus), default=RecordStatus.active, index=True
    )
    image_id: Mapped[int | None] = mapped_column(ForeignKey("file_assets.id"), nullable=True)
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)

    category = relationship("Category", back_populates="products")
    inventory = relationship("Inventory", back_populates="product", uselist=False)
    image = relationship("FileAsset", foreign_keys=[image_id])
    created_by = relationship("User", foreign_keys=[created_by_id])
    order_items = relationship("OrderItem", back_populates="product")
    reviews = relationship("Review", back_populates="product")

