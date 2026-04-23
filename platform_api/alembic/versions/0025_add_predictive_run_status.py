"""add predictive run status

Revision ID: 0025_add_predictive_run_status
Revises: 0024_add_predictive_runs
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0025_add_predictive_run_status"
down_revision = "0024_add_predictive_runs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("predictive_runs", sa.Column("status", sa.String(length=50), nullable=False, server_default="queued"))
    op.add_column("predictive_runs", sa.Column("error_message", sa.String(length=1000), nullable=True))
    op.add_column("predictive_runs", sa.Column("started_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("predictive_runs", sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True))
    op.create_index("idx_predictive_runs_status", "predictive_runs", ["status"])
    op.create_index("idx_predictive_runs_started_at", "predictive_runs", ["started_at"])
    op.create_index("idx_predictive_runs_finished_at", "predictive_runs", ["finished_at"])


def downgrade() -> None:
    op.drop_index("idx_predictive_runs_finished_at", table_name="predictive_runs")
    op.drop_index("idx_predictive_runs_started_at", table_name="predictive_runs")
    op.drop_index("idx_predictive_runs_status", table_name="predictive_runs")
    op.drop_column("predictive_runs", "finished_at")
    op.drop_column("predictive_runs", "started_at")
    op.drop_column("predictive_runs", "error_message")
    op.drop_column("predictive_runs", "status")
