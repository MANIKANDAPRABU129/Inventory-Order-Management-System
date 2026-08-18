from __future__ import annotations

from pathlib import Path

from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
import app.models  # noqa: F401


def init_db() -> None:
    Path("data").mkdir(exist_ok=True)
    Path(settings.upload_dir).mkdir(exist_ok=True)
    Path(settings.upload_dir, "products").mkdir(exist_ok=True)
    Path(settings.upload_dir, "profiles").mkdir(exist_ok=True)
    Base.metadata.create_all(bind=engine)

