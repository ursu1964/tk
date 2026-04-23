"""add predictive runs

Revision ID: 0024_add_predictive_runs
Revises: 0023_add_tenant_isolation
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0024_add_predictive_runs"
down_revision = "0023_add_tenant_isolation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "predictive_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.String(length=100), nullable=False, server_default="default"),
        sa.Column("incident_id", sa.String(length=100), nullable=False),
        sa.Column("scenario_code", sa.String(length=100), nullable=False),
        sa.Column("steps", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("chaos_intensity", sa.Float(), nullable=False, server_default="0"),
        sa.Column("execution_context", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("baseline_forecast", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("forecast", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("comparison", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("ranked_scenarios", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("simulation", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("advisory", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("topology_intelligence", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )
    op.create_index("idx_predictive_runs_tenant_id", "predictive_runs", ["tenant_id"])
    op.create_index("idx_predictive_runs_incident_id", "predictive_runs", ["incident_id"])
    op.create_index("idx_predictive_runs_scenario_code", "predictive_runs", ["scenario_code"])


def downgrade() -> None:
    op.drop_index("idx_predictive_runs_scenario_code", table_name="predictive_runs")
    op.drop_index("idx_predictive_runs_incident_id", table_name="predictive_runs")
    op.drop_index("idx_predictive_runs_tenant_id", table_name="predictive_runs")
    op.drop_table("predictive_runs")
