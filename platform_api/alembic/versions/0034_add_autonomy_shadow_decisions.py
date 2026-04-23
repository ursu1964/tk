"""add autonomy shadow decisions

Revision ID: 0034_add_autonomy_shadow_decisions
Revises: 0033_add_control_actions
Create Date: 2026-04-22 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0034_add_autonomy_shadow_decisions"
down_revision = "0033_add_control_actions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "autonomy_shadow_decisions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("tenant_id", sa.String(length=100), nullable=False, server_default="default"),
        sa.Column("incident_id", sa.String(length=100), nullable=False),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("decision_kind", sa.String(length=50), nullable=False, server_default="preview"),
        sa.Column("mode", sa.String(length=50), nullable=False, server_default="shadow"),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("rank", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("confidence", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("policy_result", sa.String(length=50), nullable=True),
        sa.Column("approval_required", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("advisory_only", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("context", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("decision", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_autonomy_shadow_decisions_tenant_id", "autonomy_shadow_decisions", ["tenant_id"])
    op.create_index("ix_autonomy_shadow_decisions_incident_id", "autonomy_shadow_decisions", ["incident_id"])
    op.create_index("ix_autonomy_shadow_decisions_action", "autonomy_shadow_decisions", ["action"])
    op.create_index("ix_autonomy_shadow_decisions_decision_kind", "autonomy_shadow_decisions", ["decision_kind"])
    op.create_index("ix_autonomy_shadow_decisions_status", "autonomy_shadow_decisions", ["status"])
    op.create_index("ix_autonomy_shadow_decisions_created_at", "autonomy_shadow_decisions", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_autonomy_shadow_decisions_created_at", table_name="autonomy_shadow_decisions")
    op.drop_index("ix_autonomy_shadow_decisions_status", table_name="autonomy_shadow_decisions")
    op.drop_index("ix_autonomy_shadow_decisions_decision_kind", table_name="autonomy_shadow_decisions")
    op.drop_index("ix_autonomy_shadow_decisions_action", table_name="autonomy_shadow_decisions")
    op.drop_index("ix_autonomy_shadow_decisions_incident_id", table_name="autonomy_shadow_decisions")
    op.drop_index("ix_autonomy_shadow_decisions_tenant_id", table_name="autonomy_shadow_decisions")
    op.drop_table("autonomy_shadow_decisions")
