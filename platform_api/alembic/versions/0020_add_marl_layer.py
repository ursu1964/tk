"""add marl layer

Revision ID: 0020_add_marl_layer
Revises: 0019_add_evolution_outcomes
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0020_add_marl_layer"
down_revision = "0019_add_evolution_outcomes"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "marl_training_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("policy_name", sa.String(length=100), nullable=False),
        sa.Column("dataset_version", sa.String(length=100), nullable=False),
        sa.Column("environment", sa.String(length=50), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="queued"),
        sa.Column("parameters", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("metrics", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_marl_training_runs_policy_name", "marl_training_runs", ["policy_name"])
    op.create_index("ix_marl_training_runs_dataset_version", "marl_training_runs", ["dataset_version"])
    op.create_index("ix_marl_training_runs_environment", "marl_training_runs", ["environment"])
    op.create_index("ix_marl_training_runs_status", "marl_training_runs", ["status"])
    op.create_index("ix_marl_training_runs_created_at", "marl_training_runs", ["created_at"])

    op.create_table(
        "marl_policy_versions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("policy_name", sa.String(length=100), nullable=False),
        sa.Column("version", sa.String(length=100), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="candidate"),
        sa.Column("artifact_path", sa.Text(), nullable=False, server_default=""),
        sa.Column("metrics", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("approved_by", sa.String(length=100), nullable=True),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("uq_marl_policy_name_version", "marl_policy_versions", ["policy_name", "version"], unique=True)
    op.create_index("ix_marl_policy_versions_status", "marl_policy_versions", ["status"])
    op.create_index("ix_marl_policy_versions_created_at", "marl_policy_versions", ["created_at"])

    op.create_table(
        "marl_recommendations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("analysis_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("scenario_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("policy_version_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("target_node_id", sa.String(length=255), nullable=False),
        sa.Column("proposed_action", sa.String(length=100), nullable=False),
        sa.Column("rationale", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("risk_level", sa.String(length=50), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="ready"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("score", sa.Float(), nullable=False, server_default="0.0"),
    )
    op.create_index("ix_marl_recommendations_analysis_id", "marl_recommendations", ["analysis_id"])
    op.create_index("ix_marl_recommendations_scenario_id", "marl_recommendations", ["scenario_id"])
    op.create_index("ix_marl_recommendations_policy_version_id", "marl_recommendations", ["policy_version_id"])
    op.create_index("ix_marl_recommendations_target_node_id", "marl_recommendations", ["target_node_id"])
    op.create_index("ix_marl_recommendations_proposed_action", "marl_recommendations", ["proposed_action"])
    op.create_index("ix_marl_recommendations_risk_level", "marl_recommendations", ["risk_level"])
    op.create_index("ix_marl_recommendations_status", "marl_recommendations", ["status"])
    op.create_index("ix_marl_recommendations_created_at", "marl_recommendations", ["created_at"])

    op.create_table(
        "marl_episodes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("marl_run_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("marl_training_runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("scenario_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("reward", sa.Float(), nullable=False),
        sa.Column("steps", sa.Integer(), nullable=False),
        sa.Column("metrics", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_marl_episodes_marl_run_id", "marl_episodes", ["marl_run_id"])
    op.create_index("ix_marl_episodes_scenario_id", "marl_episodes", ["scenario_id"])
    op.create_index("ix_marl_episodes_created_at", "marl_episodes", ["created_at"])

    op.create_table(
        "marl_shadow_decisions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("recommendation_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("baseline_action", sa.String(length=100), nullable=False),
        sa.Column("marl_action", sa.String(length=100), nullable=False),
        sa.Column("actual_outcome", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("comparison", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_marl_shadow_decisions_recommendation_id", "marl_shadow_decisions", ["recommendation_id"])
    op.create_index("ix_marl_shadow_decisions_created_at", "marl_shadow_decisions", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_marl_shadow_decisions_created_at", table_name="marl_shadow_decisions")
    op.drop_index("ix_marl_shadow_decisions_recommendation_id", table_name="marl_shadow_decisions")
    op.drop_table("marl_shadow_decisions")

    op.drop_index("ix_marl_episodes_created_at", table_name="marl_episodes")
    op.drop_index("ix_marl_episodes_scenario_id", table_name="marl_episodes")
    op.drop_index("ix_marl_episodes_marl_run_id", table_name="marl_episodes")
    op.drop_table("marl_episodes")

    op.drop_index("ix_marl_recommendations_created_at", table_name="marl_recommendations")
    op.drop_index("ix_marl_recommendations_status", table_name="marl_recommendations")
    op.drop_index("ix_marl_recommendations_risk_level", table_name="marl_recommendations")
    op.drop_index("ix_marl_recommendations_proposed_action", table_name="marl_recommendations")
    op.drop_index("ix_marl_recommendations_target_node_id", table_name="marl_recommendations")
    op.drop_index("ix_marl_recommendations_policy_version_id", table_name="marl_recommendations")
    op.drop_index("ix_marl_recommendations_scenario_id", table_name="marl_recommendations")
    op.drop_index("ix_marl_recommendations_analysis_id", table_name="marl_recommendations")
    op.drop_table("marl_recommendations")

    op.drop_index("ix_marl_policy_versions_created_at", table_name="marl_policy_versions")
    op.drop_index("ix_marl_policy_versions_status", table_name="marl_policy_versions")
    op.drop_index("uq_marl_policy_name_version", table_name="marl_policy_versions")
    op.drop_table("marl_policy_versions")

    op.drop_index("ix_marl_training_runs_created_at", table_name="marl_training_runs")
    op.drop_index("ix_marl_training_runs_status", table_name="marl_training_runs")
    op.drop_index("ix_marl_training_runs_environment", table_name="marl_training_runs")
    op.drop_index("ix_marl_training_runs_dataset_version", table_name="marl_training_runs")
    op.drop_index("ix_marl_training_runs_policy_name", table_name="marl_training_runs")
    op.drop_table("marl_training_runs")
