from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Notification
from app.repositories.base import BaseRepository


class NotificationRepository(BaseRepository[Notification]):
    def __init__(self, db: Session):
        super().__init__(Notification, db)

    def list_for_user(self, user_id: int, offset: int, limit: int) -> tuple[list[Notification], int]:
        statement = select(Notification).where(Notification.user_id == user_id)
        total = self.count(statement)
        items = self.db.scalars(
            statement.order_by(Notification.created_at.desc()).offset(offset).limit(limit)
        ).all()
        return list(items), total

