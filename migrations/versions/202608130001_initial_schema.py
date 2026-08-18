"""initial schema

Revision ID: 202608130001
Revises:
Create Date: 2026-08-13
"""
from __future__ import annotations

from alembic import op

from app.db.base import Base
import app.models  # noqa: F401


revision = "202608130001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)

