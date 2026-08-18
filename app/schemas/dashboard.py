from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel


class AdminDashboard(BaseModel):
    total_customers: int
    total_staff: int
    total_products: int
    total_categories: int
    total_orders: int
    pending_orders: int
    completed_orders: int
    cancelled_orders: int
    low_stock_products: int
    total_revenue: Decimal


class StaffDashboard(BaseModel):
    total_products: int
    low_stock_products: int
    todays_orders: int
    pending_orders: int
    completed_orders: int


class CustomerDashboard(BaseModel):
    total_orders: int
    pending_orders: int
    completed_orders: int
    cancelled_orders: int
    total_amount_spent: Decimal

