from __future__ import annotations

from decimal import Decimal

from app.core.security import get_password_hash
from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.models import Category, Inventory, Product, RecordStatus, User, UserRole
from app.repositories.users import UserRepository


def seed() -> None:
    init_db()
    db = SessionLocal()
    try:
        users = UserRepository(db)
        demo_users = [
            ("admin@example.com", "Admin User", UserRole.admin),
            ("staff@example.com", "Staff User", UserRole.staff),
            ("customer@example.com", "Customer User", UserRole.customer),
        ]
        for email, name, role in demo_users:
            if users.get_by_email(email) is None:
                db.add(
                    User(
                        email=email,
                        full_name=name,
                        role=role,
                        hashed_password=get_password_hash("Password@123"),
                    )
                )
        db.flush()

        category = db.query(Category).filter(Category.name == "Electronics").first()
        if category is None:
            category = Category(
                name="Electronics",
                description="Electronic devices and accessories",
                status=RecordStatus.active,
            )
            db.add(category)
            db.flush()

        product = db.query(Product).filter(Product.sku == "PHONE-001").first()
        if product is None:
            product = Product(
                name="Smart Phone",
                description="Demo active product",
                category_id=category.id,
                price=Decimal("12999.00"),
                sku="PHONE-001",
                stock_quantity=25,
                status=RecordStatus.active,
            )
            db.add(product)
            db.flush()
            db.add(
                Inventory(
                    product_id=product.id,
                    current_stock=25,
                    minimum_stock_level=5,
                    maximum_stock_level=100,
                )
            )
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
    print("Seed data created. Demo password for all users: Password@123")

