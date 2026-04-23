"""add autonomy layer

Revision ID: 0013_add_autonomy_layer
Revises: 0012_add_runtime_job_queue
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0013_add_autonomy_layer"
down_revision = "0012_add_runtime_job_queue"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "approval_queue",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("risk", sa.String(length=50), nullable=False),
        sa.Column("context", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="pending"),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("decided_by", sa.String(length=100), nullable=True),
        sa.Column("decision_note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_approval_queue_action", "approval_queue", ["action"])
    op.create_index("ix_approval_queue_status", "approval_queue", ["status"])
    op.create_index("ix_approval_queue_created_at", "approval_queue", ["created_at"])

    op.create_table(
        "autonomy_action_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("risk", sa.String(length=50), nullable=False),
        sa.Column("result_state", sa.String(length=50), nullable=False),
        sa.Column("policy_result", sa.String(length=50), nullable=True),
        sa.Column("actor", sa.String(length=100), nullable=True),
        sa.Column("context", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("details", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_autonomy_action_events_action", "autonomy_action_events", ["action"])
    op.create_index("ix_autonomy_action_events_result_state", "autonomy_action_events", ["result_state"])
    op.create_index("ix_autonomy_action_events_created_at", "autonomy_action_events", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_autonomy_action_events_created_at", table_name="autonomy_action_events")
    op.drop_index("ix_autonomy_action_events_result_state", table_name="autonomy_action_events")
    op.drop_index("ix_autonomy_action_events_action", table_name="autonomy_action_events")
    op.drop_table("autonomy_action_events")

    op.drop_index("ix_approval_queue_created_at", table_name="approval_queue")
    op.drop_index("ix_approval_queue_status", table_name="approval_queue")
    op.drop_index("ix_approval_queue_action", table_name="approval_queue")
    op.drop_table("approval_queue")
