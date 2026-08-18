from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Category, RecordStatus
from app.repositories.categories import CategoryRepository
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = CategoryRepository(db)

    def create(self, payload: CategoryCreate) -> Category:
        if self.repo.get_by_name(payload.name):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category name already exists")
        category = Category(**payload.model_dump())
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category

    def list(
        self, query: str | None, status_filter: RecordStatus | None, offset: int, limit: int
    ) -> tuple[list[Category], int]:
        return self.repo.search(query, status_filter, offset, limit)

    def get(self, category_id: int) -> Category:
        category = self.repo.get(category_id)
        if category is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        return category

    def update(self, category_id: int, payload: CategoryUpdate) -> Category:
        category = self.get(category_id)
        data = payload.model_dump(exclude_unset=True)
        if "name" in data and data["name"]:
            existing = self.repo.get_by_name(data["name"])
            if existing and existing.id != category.id:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category name already exists")
        for key, value in data.items():
            setattr(category, key, value)
        self.db.commit()
        self.db.refresh(category)
        return category

    def delete(self, category_id: int) -> None:
        category = self.get(category_id)
        if category.products:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete a category that has products",
            )
        self.db.delete(category)
        self.db.commit()

