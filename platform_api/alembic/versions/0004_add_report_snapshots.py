"""add report snapshots

Revision ID: 0004_add_report_snapshots
Revises: 0003_add_event_server_links
Create Date: 2026-04-21 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0004_add_report_snapshots"
down_revision = "0003_add_event_server_links"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "report_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("report_name", sa.String(length=255), nullable=False),
        sa.Column("report_type", sa.String(length=100), nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("generated_by", sa.String(length=100), nullable=False),
        sa.Column("summary_text", sa.Text(), nullable=True),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
    )
    op.create_index("ix_report_snapshots_report_name", "report_snapshots", ["report_name"])
    op.create_index("ix_report_snapshots_report_type", "report_snapshots", ["report_type"])
    op.create_index("ix_report_snapshots_generated_at", "report_snapshots", ["generated_at"])


def downgrade() -> None:
    op.drop_index("ix_report_snapshots_generated_at", table_name="report_snapshots")
    op.drop_index("ix_report_snapshots_report_type", table_name="report_snapshots")
    op.drop_index("ix_report_snapshots_report_name", table_name="report_snapshots")
    op.drop_table("report_snapshots")
