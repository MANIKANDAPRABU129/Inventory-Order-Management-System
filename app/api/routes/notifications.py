from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db, pagination
from app.models import Notification, User
from app.schemas.common import Page, PaginationParams
from app.schemas.notification import NotificationRead
from app.services.notifications import NotificationService


router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=Page[NotificationRead])
def list_notifications(
    page: PaginationParams = Depends(pagination),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Page[NotificationRead]:
    items, total = NotificationService(db).list_for_user(current_user, page.offset, page.page_size)
    return Page(items=items, total=total, page=page.page, page_size=page.page_size)


@router.put("/{notification_id}/read", response_model=NotificationRead)
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Notification:
    return NotificationService(db).mark_read(notification_id, current_user)

