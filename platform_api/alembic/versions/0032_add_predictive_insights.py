"""add predictive insights

Revision ID: 0032_add_predictive_insights
Revises: 0031_add_decision_records_and_audit_events
Create Date: 2026-04-22 02:20:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "0032_add_predictive_insights"
down_revision = "0031_add_decision_records_and_audit_events"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "predictive_runs",
        sa.Column("predictive_insight", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
    )
    op.alter_column("predictive_runs", "predictive_insight", server_default=None)

    op.create_table(
        "predictive_insights",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("tenant_id", sa.Text(), nullable=False, server_default=sa.text("'default'")),
        sa.Column("incident_id", sa.Text(), nullable=False),
        sa.Column("scenario_code", sa.String(length=100), nullable=False),
        sa.Column("risk_score", sa.Float(), nullable=False, server_default=sa.text("0.0")),
        sa.Column("chaos_score", sa.Float(), nullable=False, server_default=sa.text("0.0")),
        sa.Column("predicted_load", sa.Float(), nullable=False, server_default=sa.text("0.0")),
        sa.Column("entropy_current", sa.Float(), nullable=False, server_default=sa.text("0.0")),
        sa.Column("entropy_forecast", sa.Float(), nullable=False, server_default=sa.text("0.0")),
        sa.Column("classification", sa.String(length=50), nullable=False, server_default=sa.text("'low'")),
        sa.Column("proactive_action", sa.String(length=100), nullable=False, server_default=sa.text("'monitor'")),
        sa.Column("advisory_only", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("signals", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("details", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index(op.f("ix_predictive_insights_tenant_id"), "predictive_insights", ["tenant_id"], unique=False)
    op.create_index(op.f("ix_predictive_insights_incident_id"), "predictive_insights", ["incident_id"], unique=False)
    op.create_index(op.f("ix_predictive_insights_scenario_code"), "predictive_insights", ["scenario_code"], unique=False)
    op.create_index(op.f("ix_predictive_insights_created_at"), "predictive_insights", ["created_at"], unique=False)
    op.alter_column("predictive_insights", "tenant_id", server_default=None)
    op.alter_column("predictive_insights", "risk_score", server_default=None)
    op.alter_column("predictive_insights", "chaos_score", server_default=None)
    op.alter_column("predictive_insights", "predicted_load", server_default=None)
    op.alter_column("predictive_insights", "entropy_current", server_default=None)
    op.alter_column("predictive_insights", "entropy_forecast", server_default=None)
    op.alter_column("predictive_insights", "classification", server_default=None)
    op.alter_column("predictive_insights", "proactive_action", server_default=None)
    op.alter_column("predictive_insights", "advisory_only", server_default=None)
    op.alter_column("predictive_insights", "signals", server_default=None)
    op.alter_column("predictive_insights", "details", server_default=None)


def downgrade() -> None:
    op.drop_index(op.f("ix_predictive_insights_created_at"), table_name="predictive_insights")
    op.drop_index(op.f("ix_predictive_insights_scenario_code"), table_name="predictive_insights")
    op.drop_index(op.f("ix_predictive_insights_incident_id"), table_name="predictive_insights")
    op.drop_index(op.f("ix_predictive_insights_tenant_id"), table_name="predictive_insights")
    op.drop_table("predictive_insights")
    op.drop_column("predictive_runs", "predictive_insight")

