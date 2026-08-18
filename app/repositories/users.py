from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import User, UserRole
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self, db: Session):
        super().__init__(User, db)

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(func.lower(User.email) == email.lower()))

    def count_all(self) -> int:
        return self.db.scalar(select(func.count(User.id))) or 0

    def count_by_role(self, role: UserRole) -> int:
        return self.db.scalar(select(func.count(User.id)).where(User.role == role)) or 0

