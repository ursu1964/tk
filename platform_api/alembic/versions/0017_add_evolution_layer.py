"""add evolution layer

Revision ID: 0017_add_evolution_layer
Revises: 0016_add_agents_layer
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0017_add_evolution_layer"
down_revision = "0016_add_agents_layer"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "evolution_log",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("component", sa.String(length=100), nullable=False),
        sa.Column("version_from", sa.String(length=100), nullable=False),
        sa.Column("version_to", sa.String(length=100), nullable=False),
        sa.Column("change", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("outcome", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_evolution_log_component", "evolution_log", ["component"])
    op.create_index("ix_evolution_log_version_from", "evolution_log", ["version_from"])
    op.create_index("ix_evolution_log_version_to", "evolution_log", ["version_to"])
    op.create_index("ix_evolution_log_created_at", "evolution_log", ["created_at"])

    op.create_table(
        "evolution_strategy_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("component", sa.String(length=100), nullable=False),
        sa.Column("strategy_code", sa.String(length=100), nullable=False),
        sa.Column("version", sa.String(length=100), nullable=False),
        sa.Column("weights", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("metrics", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="candidate"),
        sa.Column("score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_evolution_strategy_snapshots_component", "evolution_strategy_snapshots", ["component"])
    op.create_index("ix_evolution_strategy_snapshots_strategy_code", "evolution_strategy_snapshots", ["strategy_code"])
    op.create_index("ix_evolution_strategy_snapshots_version", "evolution_strategy_snapshots", ["version"])
    op.create_index("ix_evolution_strategy_snapshots_status", "evolution_strategy_snapshots", ["status"])
    op.create_index("ix_evolution_strategy_snapshots_score", "evolution_strategy_snapshots", ["score"])
    op.create_index("ix_evolution_strategy_snapshots_created_at", "evolution_strategy_snapshots", ["created_at"])

    op.create_table(
        "evolution_policy_suggestions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("component", sa.String(length=100), nullable=False),
        sa.Column("suggestion_code", sa.String(length=100), nullable=False),
        sa.Column("suggestion", sa.Text(), nullable=False),
        sa.Column("expected_gain", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("risk", sa.String(length=50), nullable=False, server_default="low"),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="pending"),
        sa.Column("context", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("decided_by", sa.String(length=100), nullable=True),
        sa.Column("decision_note", sa.Text(), nullable=True),
    )
    op.create_index("ix_evolution_policy_suggestions_component", "evolution_policy_suggestions", ["component"])
    op.create_index("ix_evolution_policy_suggestions_suggestion_code", "evolution_policy_suggestions", ["suggestion_code"], unique=True)
    op.create_index("ix_evolution_policy_suggestions_risk", "evolution_policy_suggestions", ["risk"])
    op.create_index("ix_evolution_policy_suggestions_status", "evolution_policy_suggestions", ["status"])
    op.create_index("ix_evolution_policy_suggestions_created_at", "evolution_policy_suggestions", ["created_at"])

    op.create_table(
        "evolution_guardrails",
        sa.Column("name", sa.String(length=100), primary_key=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("severity", sa.String(length=50), nullable=False, server_default="hard"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "evolution_state",
        sa.Column("name", sa.String(length=100), primary_key=True),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("version", sa.String(length=100), nullable=False, server_default="v1"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("note", sa.String(length=255), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("evolution_state")
    op.drop_table("evolution_guardrails")

    op.drop_index("ix_evolution_policy_suggestions_created_at", table_name="evolution_policy_suggestions")
    op.drop_index("ix_evolution_policy_suggestions_status", table_name="evolution_policy_suggestions")
    op.drop_index("ix_evolution_policy_suggestions_risk", table_name="evolution_policy_suggestions")
    op.drop_index("ix_evolution_policy_suggestions_suggestion_code", table_name="evolution_policy_suggestions")
    op.drop_index("ix_evolution_policy_suggestions_component", table_name="evolution_policy_suggestions")
    op.drop_table("evolution_policy_suggestions")

    op.drop_index("ix_evolution_strategy_snapshots_created_at", table_name="evolution_strategy_snapshots")
    op.drop_index("ix_evolution_strategy_snapshots_score", table_name="evolution_strategy_snapshots")
    op.drop_index("ix_evolution_strategy_snapshots_status", table_name="evolution_strategy_snapshots")
    op.drop_index("ix_evolution_strategy_snapshots_version", table_name="evolution_strategy_snapshots")
    op.drop_index("ix_evolution_strategy_snapshots_strategy_code", table_name="evolution_strategy_snapshots")
    op.drop_index("ix_evolution_strategy_snapshots_component", table_name="evolution_strategy_snapshots")
    op.drop_table("evolution_strategy_snapshots")

    op.drop_index("ix_evolution_log_created_at", table_name="evolution_log")
    op.drop_index("ix_evolution_log_version_to", table_name="evolution_log")
    op.drop_index("ix_evolution_log_version_from", table_name="evolution_log")
    op.drop_index("ix_evolution_log_component", table_name="evolution_log")
    op.drop_table("evolution_log")
