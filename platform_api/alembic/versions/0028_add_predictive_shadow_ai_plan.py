"""add predictive shadow ai plan

Revision ID: 0028_add_predictive_shadow_ai_plan
Revises: 0027_add_predictive_model_breakdown
Create Date: 2026-04-22 01:30:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = "0028_add_predictive_shadow_ai_plan"
down_revision = "0027_add_predictive_model_breakdown"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "predictive_runs",
        sa.Column(
            "shadow_ai_plan",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
    )


def downgrade() -> None:
    op.drop_column("predictive_runs", "shadow_ai_plan")
