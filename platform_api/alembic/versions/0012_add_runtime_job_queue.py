"""add runtime job queue

Revision ID: 0012_add_runtime_job_queue
Revises: 0011_add_scale_maturity
Create Date: 2026-04-21 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0012_add_runtime_job_queue"
down_revision = "0011_add_scale_maturity"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "job_queue",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("job_type", sa.Text(), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="pending"),
        sa.Column("priority", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("partition_key", sa.Text(), nullable=True),
        sa.Column("environment", sa.Text(), nullable=False, server_default="dev"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("error_message", sa.Text(), nullable=True),
    )
    op.create_index("idx_job_status", "job_queue", ["status"])
    op.create_index("idx_job_partition", "job_queue", ["partition_key"])
    op.create_index("idx_job_priority", "job_queue", ["priority"])
    op.create_index("idx_job_env", "job_queue", ["environment"])


def downgrade() -> None:
    op.drop_index("idx_job_env", table_name="job_queue")
    op.drop_index("idx_job_priority", table_name="job_queue")
    op.drop_index("idx_job_partition", table_name="job_queue")
    op.drop_index("idx_job_status", table_name="job_queue")
    op.drop_table("job_queue")
