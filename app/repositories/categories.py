from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Category, RecordStatus
from app.repositories.base import BaseRepository


class CategoryRepository(BaseRepository[Category]):
    def __init__(self, db: Session):
        super().__init__(Category, db)

    def get_by_name(self, name: str) -> Category | None:
        return self.db.scalar(select(Category).where(func.lower(Category.name) == name.lower()))

    def search(
        self,
        query: str | None,
        status: RecordStatus | None,
        offset: int,
        limit: int,
    ) -> tuple[list[Category], int]:
        statement = select(Category)
        if query:
            like = f"%{query.lower()}%"
            statement = statement.where(func.lower(Category.name).like(like))
        if status:
            statement = statement.where(Category.status == status)
        total = self.count(statement)
        items = self.db.scalars(statement.order_by(Category.name).offset(offset).limit(limit)).all()
        return list(items), total

