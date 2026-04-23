"""add control actions

Revision ID: 0033_add_control_actions
Revises: 0032_add_predictive_insights
Create Date: 2026-04-22 03:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "0033_add_control_actions"
down_revision = "0032_add_predictive_insights"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "control_actions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("tenant_id", sa.Text(), nullable=False, server_default=sa.text("'default'")),
        sa.Column("incident_id", sa.Text(), nullable=False),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("mode", sa.String(length=50), nullable=False, server_default=sa.text("'manual_required'")),
        sa.Column("canary_passed", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("rollback_triggered", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("result", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("verification", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("decision", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("reward", sa.Float(), nullable=False, server_default=sa.text("0.0")),
        sa.Column("status", sa.String(length=50), nullable=False, server_default=sa.text("'pending'")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index(op.f("ix_control_actions_tenant_id"), "control_actions", ["tenant_id"], unique=False)
    op.create_index(op.f("ix_control_actions_incident_id"), "control_actions", ["incident_id"], unique=False)
    op.create_index(op.f("ix_control_actions_action"), "control_actions", ["action"], unique=False)
    op.create_index(op.f("ix_control_actions_status"), "control_actions", ["status"], unique=False)
    op.create_index(op.f("ix_control_actions_created_at"), "control_actions", ["created_at"], unique=False)
    op.alter_column("control_actions", "tenant_id", server_default=None)
    op.alter_column("control_actions", "mode", server_default=None)
    op.alter_column("control_actions", "canary_passed", server_default=None)
    op.alter_column("control_actions", "rollback_triggered", server_default=None)
    op.alter_column("control_actions", "result", server_default=None)
    op.alter_column("control_actions", "verification", server_default=None)
    op.alter_column("control_actions", "decision", server_default=None)
    op.alter_column("control_actions", "reward", server_default=None)
    op.alter_column("control_actions", "status", server_default=None)


def downgrade() -> None:
    op.drop_index(op.f("ix_control_actions_created_at"), table_name="control_actions")
    op.drop_index(op.f("ix_control_actions_status"), table_name="control_actions")
    op.drop_index(op.f("ix_control_actions_action"), table_name="control_actions")
    op.drop_index(op.f("ix_control_actions_incident_id"), table_name="control_actions")
    op.drop_index(op.f("ix_control_actions_tenant_id"), table_name="control_actions")
    op.drop_table("control_actions")
