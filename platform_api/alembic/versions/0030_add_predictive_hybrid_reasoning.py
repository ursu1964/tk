"""add predictive hybrid reasoning

Revision ID: 0030_add_predictive_hybrid_reasoning
Revises: 0029_add_predictive_anomaly_summary
Create Date: 2026-04-22 01:16:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "0030_add_predictive_hybrid_reasoning"
down_revision = "0029_add_predictive_anomaly_summary"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "predictive_runs",
        sa.Column("hybrid_reasoning", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
    )
    op.alter_column("predictive_runs", "hybrid_reasoning", server_default=None)


def downgrade() -> None:
    op.drop_column("predictive_runs", "hybrid_reasoning")
