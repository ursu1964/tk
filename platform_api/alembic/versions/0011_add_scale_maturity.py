"""add scale maturity

Revision ID: 0011_add_scale_maturity
Revises: 0010_add_runtime_hardening
Create Date: 2026-04-21 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0011_add_scale_maturity"
down_revision = "0010_add_runtime_hardening"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "report_outbound_jobs",
        sa.Column("environment", sa.String(length=50), nullable=False, server_default="local"),
    )
    op.add_column(
        "report_outbound_jobs",
        sa.Column("priority", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "report_outbound_jobs",
        sa.Column("partition_key", sa.String(length=100), nullable=False, server_default="general"),
    )
    op.create_index("ix_report_outbound_jobs_environment", "report_outbound_jobs", ["environment"])
    op.create_index("ix_report_outbound_jobs_priority", "report_outbound_jobs", ["priority"])
    op.create_index("ix_report_outbound_jobs_partition_key", "report_outbound_jobs", ["partition_key"])


def downgrade() -> None:
    op.drop_index("ix_report_outbound_jobs_partition_key", table_name="report_outbound_jobs")
    op.drop_index("ix_report_outbound_jobs_priority", table_name="report_outbound_jobs")
    op.drop_index("ix_report_outbound_jobs_environment", table_name="report_outbound_jobs")
    op.drop_column("report_outbound_jobs", "partition_key")
    op.drop_column("report_outbound_jobs", "priority")
    op.drop_column("report_outbound_jobs", "environment")
