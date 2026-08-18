from __future__ import annotations

from datetime import datetime, timezone

from fastapi import BackgroundTasks, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import Notification, NotificationType, User, UserRole
from app.repositories.notifications import NotificationRepository


def dispatch_notification(notification_id: int) -> None:
    # Placeholder for email, SMS, websocket, or queue integration.
    return None


class NotificationService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = NotificationRepository(db)

    def create(
        self,
        *,
        user_id: int | None,
        title: str,
        message: str,
        notification_type: NotificationType,
        background_tasks: BackgroundTasks | None = None,
        payload: dict | None = None,
    ) -> Notification:
        notification = Notification(
            user_id=user_id,
            title=title,
            message=message,
            type=notification_type,
            payload=payload or {},
        )
        self.db.add(notification)
        self.db.flush()
        if background_tasks:
            background_tasks.add_task(dispatch_notification, notification.id)
        return notification

    def list_for_user(self, user: User, offset: int, limit: int) -> tuple[list[Notification], int]:
        statement = select(Notification).where(Notification.user_id == user.id)
        if user.role in {UserRole.admin, UserRole.staff}:
            statement = select(Notification).where(
                or_(Notification.user_id == user.id, Notification.user_id.is_(None))
            )
        total = self.repo.count(statement)
        items = self.db.scalars(
            statement.order_by(Notification.created_at.desc()).offset(offset).limit(limit)
        ).all()
        return list(items), total

    def mark_read(self, notification_id: int, user: User) -> Notification:
        notification = self.repo.get(notification_id)
        if notification is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
        if notification.user_id not in {user.id, None}:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Notification not accessible")
        notification.is_read = True
        notification.read_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(notification)
        return notification

