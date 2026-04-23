"""add evolution outcomes

Revision ID: 0019_add_evolution_outcomes
Revises: 0018_add_observability_layer
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = "0019_add_evolution_outcomes"
down_revision = "0018_add_observability_layer"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "action_outcomes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("action", sa.String(length=100), nullable=False, index=True),
        sa.Column("context", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("outcome", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_action_outcomes_action", "action_outcomes", ["action"])
    op.create_index("ix_action_outcomes_created_at", "action_outcomes", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_action_outcomes_created_at", table_name="action_outcomes")
    op.drop_index("ix_action_outcomes_action", table_name="action_outcomes")
    op.drop_table("action_outcomes")
