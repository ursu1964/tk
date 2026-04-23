"""compatibility marker for marl tables

Revision ID: 20260421_add_marl_tables
Revises: 0020_add_marl_layer
Create Date: 2026-04-21 00:00:00.000000

The canonical MARL schema lives in 0020_add_marl_layer.
This revision intentionally performs no schema changes so the repo can
carry the requested filename without duplicating table creation.
"""

from __future__ import annotations

from alembic import op  # noqa: F401
import sqlalchemy as sa  # noqa: F401


revision = "20260421_add_marl_tables"
down_revision = "0020_add_marl_layer"
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
