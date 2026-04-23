"""add agents layer

Revision ID: 0016_add_agents_layer
Revises: 0015_add_mlops_and_simulation
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0016_add_agents_layer"
down_revision = "0015_add_mlops_and_simulation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "agent_message_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("source", sa.String(length=100), nullable=False),
        sa.Column("target", sa.String(length=100), nullable=True),
        sa.Column("message_type", sa.String(length=100), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="published"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_agent_message_events_source", "agent_message_events", ["source"])
    op.create_index("ix_agent_message_events_target", "agent_message_events", ["target"])
    op.create_index("ix_agent_message_events_message_type", "agent_message_events", ["message_type"])
    op.create_index("ix_agent_message_events_created_at", "agent_message_events", ["created_at"])

    op.create_table(
        "agent_memory",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("context_type", sa.String(length=100), nullable=False),
        sa.Column("data", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_agent_memory_context_type", "agent_memory", ["context_type"])
    op.create_index("ix_agent_memory_created_at", "agent_memory", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_agent_memory_created_at", table_name="agent_memory")
    op.drop_index("ix_agent_memory_context_type", table_name="agent_memory")
    op.drop_table("agent_memory")

    op.drop_index("ix_agent_message_events_created_at", table_name="agent_message_events")
    op.drop_index("ix_agent_message_events_message_type", table_name="agent_message_events")
    op.drop_index("ix_agent_message_events_target", table_name="agent_message_events")
    op.drop_index("ix_agent_message_events_source", table_name="agent_message_events")
    op.drop_table("agent_message_events")
