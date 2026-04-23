"""add mlops and simulation layers

Revision ID: 0015_add_mlops_and_simulation
Revises: 0014_add_autonomy_ml_layer
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0015_add_mlops_and_simulation"
down_revision = "0014_add_autonomy_ml_layer"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "ml_experiments",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("model_name", sa.String(length=100), nullable=False),
        sa.Column("parameters", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("dataset_version", sa.String(length=100), nullable=False),
        sa.Column("feature_version", sa.String(length=100), nullable=False),
        sa.Column("metrics", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_ml_experiments_model_name", "ml_experiments", ["model_name"])
    op.create_index("ix_ml_experiments_dataset_version", "ml_experiments", ["dataset_version"])
    op.create_index("ix_ml_experiments_feature_version", "ml_experiments", ["feature_version"])
    op.create_index("ix_ml_experiments_created_at", "ml_experiments", ["created_at"])

    op.create_table(
        "feature_registry",
        sa.Column("name", sa.String(length=100), primary_key=True),
        sa.Column("version", sa.String(length=100), primary_key=True),
        sa.Column("definition", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "dataset_registry",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("dataset_version", sa.String(length=100), nullable=False),
        sa.Column("feature_version", sa.String(length=100), nullable=False),
        sa.Column("time_range", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_dataset_registry_dataset_version", "dataset_registry", ["dataset_version"])
    op.create_index("ix_dataset_registry_feature_version", "dataset_registry", ["feature_version"])
    op.create_index("ix_dataset_registry_created_at", "dataset_registry", ["created_at"])

    op.create_table(
        "model_registry",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("model_name", sa.String(length=100), nullable=False),
        sa.Column("version", sa.String(length=100), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="training"),
        sa.Column("environment", sa.String(length=50), nullable=False, server_default="local"),
        sa.Column("dataset_version", sa.String(length=100), nullable=True),
        sa.Column("feature_version", sa.String(length=100), nullable=True),
        sa.Column("experiment_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("metrics", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("drift_score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("promoted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("deprecated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_model_registry_model_name", "model_registry", ["model_name"])
    op.create_index("ix_model_registry_version", "model_registry", ["version"], unique=True)
    op.create_index("ix_model_registry_status", "model_registry", ["status"])
    op.create_index("ix_model_registry_environment", "model_registry", ["environment"])
    op.create_index("ix_model_registry_dataset_version", "model_registry", ["dataset_version"])
    op.create_index("ix_model_registry_feature_version", "model_registry", ["feature_version"])
    op.create_index("ix_model_registry_experiment_id", "model_registry", ["experiment_id"])
    op.create_index("ix_model_registry_drift_score", "model_registry", ["drift_score"])
    op.create_index("ix_model_registry_created_at", "model_registry", ["created_at"])
    op.create_index("ix_model_registry_promoted_at", "model_registry", ["promoted_at"])
    op.create_index("ix_model_registry_deprecated_at", "model_registry", ["deprecated_at"])

    op.create_table(
        "ml_model_approval_requests",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("model_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("model_name", sa.String(length=100), nullable=False),
        sa.Column("version", sa.String(length=100), nullable=False),
        sa.Column("environment", sa.String(length=50), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="pending"),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("context", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("decided_by", sa.String(length=100), nullable=True),
        sa.Column("decision_note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_ml_model_approval_requests_model_id", "ml_model_approval_requests", ["model_id"])
    op.create_index("ix_ml_model_approval_requests_model_name", "ml_model_approval_requests", ["model_name"])
    op.create_index("ix_ml_model_approval_requests_version", "ml_model_approval_requests", ["version"])
    op.create_index("ix_ml_model_approval_requests_environment", "ml_model_approval_requests", ["environment"])
    op.create_index("ix_ml_model_approval_requests_status", "ml_model_approval_requests", ["status"])
    op.create_index("ix_ml_model_approval_requests_created_at", "ml_model_approval_requests", ["created_at"])

    op.create_table(
        "ml_model_rollbacks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("from_model_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("to_model_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("details", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_ml_model_rollbacks_from_model_id", "ml_model_rollbacks", ["from_model_id"])
    op.create_index("ix_ml_model_rollbacks_to_model_id", "ml_model_rollbacks", ["to_model_id"])
    op.create_index("ix_ml_model_rollbacks_created_at", "ml_model_rollbacks", ["created_at"])

    op.create_table(
        "simulation_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("scenario_code", sa.String(length=100), nullable=False),
        sa.Column("policy_code", sa.String(length=100), nullable=True),
        sa.Column("chaos_intensity", sa.Float(), nullable=False, server_default="0.5"),
        sa.Column("steps", sa.Integer(), nullable=False, server_default="100"),
        sa.Column("initial_state", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("history", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("metrics", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("comparison", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
    )
    op.create_index("ix_simulation_runs_scenario_code", "simulation_runs", ["scenario_code"])
    op.create_index("ix_simulation_runs_policy_code", "simulation_runs", ["policy_code"])
    op.create_index("ix_simulation_runs_created_at", "simulation_runs", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_simulation_runs_created_at", table_name="simulation_runs")
    op.drop_index("ix_simulation_runs_policy_code", table_name="simulation_runs")
    op.drop_index("ix_simulation_runs_scenario_code", table_name="simulation_runs")
    op.drop_table("simulation_runs")

    op.drop_index("ix_ml_model_rollbacks_created_at", table_name="ml_model_rollbacks")
    op.drop_index("ix_ml_model_rollbacks_to_model_id", table_name="ml_model_rollbacks")
    op.drop_index("ix_ml_model_rollbacks_from_model_id", table_name="ml_model_rollbacks")
    op.drop_table("ml_model_rollbacks")

    op.drop_index("ix_ml_model_approval_requests_created_at", table_name="ml_model_approval_requests")
    op.drop_index("ix_ml_model_approval_requests_status", table_name="ml_model_approval_requests")
    op.drop_index("ix_ml_model_approval_requests_environment", table_name="ml_model_approval_requests")
    op.drop_index("ix_ml_model_approval_requests_version", table_name="ml_model_approval_requests")
    op.drop_index("ix_ml_model_approval_requests_model_name", table_name="ml_model_approval_requests")
    op.drop_index("ix_ml_model_approval_requests_model_id", table_name="ml_model_approval_requests")
    op.drop_table("ml_model_approval_requests")

    op.drop_index("ix_model_registry_deprecated_at", table_name="model_registry")
    op.drop_index("ix_model_registry_promoted_at", table_name="model_registry")
    op.drop_index("ix_model_registry_created_at", table_name="model_registry")
    op.drop_index("ix_model_registry_drift_score", table_name="model_registry")
    op.drop_index("ix_model_registry_experiment_id", table_name="model_registry")
    op.drop_index("ix_model_registry_feature_version", table_name="model_registry")
    op.drop_index("ix_model_registry_dataset_version", table_name="model_registry")
    op.drop_index("ix_model_registry_environment", table_name="model_registry")
    op.drop_index("ix_model_registry_status", table_name="model_registry")
    op.drop_index("ix_model_registry_version", table_name="model_registry")
    op.drop_index("ix_model_registry_model_name", table_name="model_registry")
    op.drop_table("model_registry")

    op.drop_index("ix_dataset_registry_created_at", table_name="dataset_registry")
    op.drop_index("ix_dataset_registry_feature_version", table_name="dataset_registry")
    op.drop_index("ix_dataset_registry_dataset_version", table_name="dataset_registry")
    op.drop_table("dataset_registry")

    op.drop_table("feature_registry")

    op.drop_index("ix_ml_experiments_created_at", table_name="ml_experiments")
    op.drop_index("ix_ml_experiments_feature_version", table_name="ml_experiments")
    op.drop_index("ix_ml_experiments_dataset_version", table_name="ml_experiments")
    op.drop_index("ix_ml_experiments_model_name", table_name="ml_experiments")
    op.drop_table("ml_experiments")
