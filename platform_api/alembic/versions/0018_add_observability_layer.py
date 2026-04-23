"""add observability layer

Revision ID: 0018_add_observability_layer
Revises: 0017_add_evolution_layer
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0018_add_observability_layer"
down_revision = "0017_add_evolution_layer"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "metrics_timeseries",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("metric_name", sa.String(length=100), nullable=False),
        sa.Column("value", sa.Float(), nullable=False),
        sa.Column("dimension", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("idx_metric_time", "metrics_timeseries", ["metric_name", "timestamp"])
    op.create_index("ix_metrics_timeseries_metric_name", "metrics_timeseries", ["metric_name"])
    op.create_index("ix_metrics_timeseries_timestamp", "metrics_timeseries", ["timestamp"])


def downgrade() -> None:
    op.drop_index("ix_metrics_timeseries_timestamp", table_name="metrics_timeseries")
    op.drop_index("ix_metrics_timeseries_metric_name", table_name="metrics_timeseries")
    op.drop_index("idx_metric_time", table_name="metrics_timeseries")
    op.drop_table("metrics_timeseries")
