"""add autonomy ml layer

Revision ID: 0014_add_autonomy_ml_layer
Revises: 0013_add_autonomy_layer
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0014_add_autonomy_ml_layer"
down_revision = "0013_add_autonomy_layer"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "autonomy_ml_forecast_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("signal_code", sa.String(length=100), nullable=False),
        sa.Column("horizon", sa.Integer(), nullable=False, server_default="6"),
        sa.Column("input_series", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("forecast", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("anomaly_score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("confidence", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_autonomy_ml_forecast_snapshots_signal_code", "autonomy_ml_forecast_snapshots", ["signal_code"])
    op.create_index("ix_autonomy_ml_forecast_snapshots_anomaly_score", "autonomy_ml_forecast_snapshots", ["anomaly_score"])
    op.create_index("ix_autonomy_ml_forecast_snapshots_confidence", "autonomy_ml_forecast_snapshots", ["confidence"])
    op.create_index("ix_autonomy_ml_forecast_snapshots_created_at", "autonomy_ml_forecast_snapshots", ["created_at"])

    op.create_table(
        "autonomy_policy_tuning_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("base_score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("tuned_score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("tuning_factor", sa.Float(), nullable=False, server_default="1.0"),
        sa.Column("evidence", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_autonomy_policy_tuning_snapshots_action", "autonomy_policy_tuning_snapshots", ["action"])
    op.create_index("ix_autonomy_policy_tuning_snapshots_tuned_score", "autonomy_policy_tuning_snapshots", ["tuned_score"])
    op.create_index("ix_autonomy_policy_tuning_snapshots_created_at", "autonomy_policy_tuning_snapshots", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_autonomy_policy_tuning_snapshots_created_at", table_name="autonomy_policy_tuning_snapshots")
    op.drop_index("ix_autonomy_policy_tuning_snapshots_tuned_score", table_name="autonomy_policy_tuning_snapshots")
    op.drop_index("ix_autonomy_policy_tuning_snapshots_action", table_name="autonomy_policy_tuning_snapshots")
    op.drop_table("autonomy_policy_tuning_snapshots")

    op.drop_index("ix_autonomy_ml_forecast_snapshots_created_at", table_name="autonomy_ml_forecast_snapshots")
    op.drop_index("ix_autonomy_ml_forecast_snapshots_confidence", table_name="autonomy_ml_forecast_snapshots")
    op.drop_index("ix_autonomy_ml_forecast_snapshots_anomaly_score", table_name="autonomy_ml_forecast_snapshots")
    op.drop_index("ix_autonomy_ml_forecast_snapshots_signal_code", table_name="autonomy_ml_forecast_snapshots")
    op.drop_table("autonomy_ml_forecast_snapshots")
