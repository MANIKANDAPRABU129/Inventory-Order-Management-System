from __future__ import annotations

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.models.enums import UserRole


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(150), index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.customer, index=True)
    is_active: Mapped[bool] = mapped_column(default=True, index=True)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    profile_image_id: Mapped[int | None] = mapped_column(ForeignKey("file_assets.id"), nullable=True)

    profile_image = relationship("FileAsset", foreign_keys=[profile_image_id], post_update=True)
    uploaded_files = relationship(
        "FileAsset", foreign_keys="FileAsset.uploaded_by_id", back_populates="uploaded_by"
    )
    orders = relationship("Order", back_populates="customer")
    reviews = relationship("Review", back_populates="customer")
    notifications = relationship("Notification", back_populates="user")

