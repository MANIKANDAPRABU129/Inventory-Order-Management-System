from __future__ import annotations

from enum import Enum


class UserRole(str, Enum):
    admin = "admin"
    staff = "staff"
    customer = "customer"


class RecordStatus(str, Enum):
    active = "active"
    inactive = "inactive"


class OrderStatus(str, Enum):
    pending = "pending"
    confirmed = "confirmed"
    shipped = "shipped"
    delivered = "delivered"
    cancelled = "cancelled"


class PaymentMethod(str, Enum):
    cash = "cash"
    card = "card"
    upi = "upi"
    bank_transfer = "bank_transfer"


class PaymentStatus(str, Enum):
    pending = "pending"
    paid = "paid"
    failed = "failed"
    refunded = "refunded"


class NotificationType(str, Enum):
    order_created = "order_created"
    order_confirmed = "order_confirmed"
    order_shipped = "order_shipped"
    order_delivered = "order_delivered"
    order_cancelled = "order_cancelled"
    low_stock = "low_stock"
    payment_completed = "payment_completed"


class FilePurpose(str, Enum):
    product_image = "product_image"
    profile_image = "profile_image"

