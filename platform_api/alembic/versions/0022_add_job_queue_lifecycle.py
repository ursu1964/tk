"""add job queue lifecycle

Revision ID: 0022_add_job_queue_lifecycle
Revises: 0021_add_event_stream
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0022_add_job_queue_lifecycle"
down_revision = "0021_add_event_stream"
branch_labels = None
depends_on = None


JOB_STATUS_VALUES = ("pending", "queued", "running", "completed", "failed", "dead_letter")


def upgrade() -> None:
    op.add_column("job_queue", sa.Column("queued_at", sa.DateTime(timezone=True), nullable=True))
    op.create_index("idx_job_queued_at", "job_queue", ["queued_at"])
    op.create_check_constraint(
        "ck_job_queue_status_lifecycle",
        "job_queue",
        f"status IN ({', '.join(repr(value) for value in JOB_STATUS_VALUES)})",
    )


def downgrade() -> None:
    op.drop_constraint("ck_job_queue_status_lifecycle", "job_queue", type_="check")
    op.drop_index("idx_job_queued_at", table_name="job_queue")
    op.drop_column("job_queue", "queued_at")
