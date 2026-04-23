"""add immutable event stream

Revision ID: 0021_add_event_stream
Revises: 20260421_add_marl_tables
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0021_add_event_stream"
down_revision = "20260421_add_marl_tables"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "event_stream",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("event_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("event_type", sa.String(length=200), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("environment", sa.String(length=50), nullable=False),
        sa.Column("anchors", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("data", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("uq_event_stream_event_id", "event_stream", ["event_id"], unique=True)
    op.create_index("ix_event_stream_event_type", "event_stream", ["event_type"])
    op.create_index("ix_event_stream_timestamp", "event_stream", ["timestamp"])
    op.create_index("ix_event_stream_environment", "event_stream", ["environment"])
    op.create_index("ix_event_stream_status", "event_stream", ["status"])
    op.create_index("ix_event_stream_created_at", "event_stream", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_event_stream_created_at", table_name="event_stream")
    op.drop_index("ix_event_stream_status", table_name="event_stream")
    op.drop_index("ix_event_stream_environment", table_name="event_stream")
    op.drop_index("ix_event_stream_timestamp", table_name="event_stream")
    op.drop_index("ix_event_stream_event_type", table_name="event_stream")
    op.drop_index("uq_event_stream_event_id", table_name="event_stream")
    op.drop_table("event_stream")
