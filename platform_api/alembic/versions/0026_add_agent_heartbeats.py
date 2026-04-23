"""add agent heartbeats

Revision ID: 0026_add_agent_heartbeats
Revises: 0025_add_predictive_run_status
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0026_add_agent_heartbeats"
down_revision = "0025_add_predictive_run_status"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "agent_heartbeats",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("role", sa.String(length=100), nullable=False),
        sa.Column("agent", sa.String(length=100), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="active"),
        sa.Column("message_type", sa.String(length=100), nullable=True),
        sa.Column("note", sa.String(length=255), nullable=True),
        sa.Column("anchors", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("observed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("idx_agent_heartbeats_role", "agent_heartbeats", ["role"])
    op.create_index("idx_agent_heartbeats_agent", "agent_heartbeats", ["agent"])
    op.create_index("idx_agent_heartbeats_observed_at", "agent_heartbeats", ["observed_at"])
    op.create_index("idx_agent_heartbeats_status", "agent_heartbeats", ["status"])


def downgrade() -> None:
    op.drop_index("idx_agent_heartbeats_status", table_name="agent_heartbeats")
    op.drop_index("idx_agent_heartbeats_observed_at", table_name="agent_heartbeats")
    op.drop_index("idx_agent_heartbeats_agent", table_name="agent_heartbeats")
    op.drop_index("idx_agent_heartbeats_role", table_name="agent_heartbeats")
    op.drop_table("agent_heartbeats")
