"""add predictive model breakdown

Revision ID: 0027_add_predictive_model_breakdown
Revises: 0026_add_agent_heartbeats
Create Date: 2026-04-21 23:59:59
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = "0027_add_predictive_model_breakdown"
down_revision = "0026_add_agent_heartbeats"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "predictive_runs",
        sa.Column("model_breakdown", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
    )


def downgrade() -> None:
    op.drop_column("predictive_runs", "model_breakdown")
