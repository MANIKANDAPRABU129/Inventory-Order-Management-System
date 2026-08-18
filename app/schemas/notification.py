from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import NotificationType


class NotificationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int | None = None
    title: str
    message: str
    type: NotificationType
    is_read: bool
    payload: dict | None = None
    created_at: datetime
    read_at: datetime | None = None

