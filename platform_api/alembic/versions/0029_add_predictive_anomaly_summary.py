"""add predictive anomaly summary

Revision ID: 0029_add_predictive_anomaly_summary
Revises: 0028_add_predictive_shadow_ai_plan
Create Date: 2026-04-22 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = "0029_add_predictive_anomaly_summary"
down_revision = "0028_add_predictive_shadow_ai_plan"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "predictive_runs",
        sa.Column("anomaly_summary", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
    )
    op.alter_column("predictive_runs", "anomaly_summary", server_default=None)


def downgrade() -> None:
    op.drop_column("predictive_runs", "anomaly_summary")
