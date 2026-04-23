"""add report governance

Revision ID: 0005_add_report_governance
Revises: 0004_add_report_snapshots
Create Date: 2026-04-21 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0005_add_report_governance"
down_revision = "0004_add_report_snapshots"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "report_audit_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "snapshot_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("report_snapshots.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("event_type", sa.String(length=100), nullable=False),
        sa.Column("actor", sa.String(length=100), nullable=True),
        sa.Column("event_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("details", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
    )
    op.create_index("ix_report_audit_logs_snapshot_id", "report_audit_logs", ["snapshot_id"])
    op.create_index("ix_report_audit_logs_event_type", "report_audit_logs", ["event_type"])
    op.create_index("ix_report_audit_logs_actor", "report_audit_logs", ["actor"])
    op.create_index("ix_report_audit_logs_event_at", "report_audit_logs", ["event_at"])

    op.create_table(
        "report_quality_checks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "snapshot_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("report_snapshots.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("check_code", sa.String(length=100), nullable=False),
        sa.Column("severity", sa.String(length=20), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("checked_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_report_quality_checks_snapshot_id", "report_quality_checks", ["snapshot_id"])
    op.create_index("ix_report_quality_checks_check_code", "report_quality_checks", ["check_code"])
    op.create_index("ix_report_quality_checks_severity", "report_quality_checks", ["severity"])
    op.create_index("ix_report_quality_checks_status", "report_quality_checks", ["status"])
    op.create_index("ix_report_quality_checks_checked_at", "report_quality_checks", ["checked_at"])

    op.create_table(
        "report_approvals",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "snapshot_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("report_snapshots.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column("state", sa.String(length=50), nullable=False, server_default="draft"),
        sa.Column("reviewer", sa.String(length=100), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("review_note", sa.Text(), nullable=True),
    )
    op.create_index("ix_report_approvals_snapshot_id", "report_approvals", ["snapshot_id"])
    op.create_index("ix_report_approvals_state", "report_approvals", ["state"])
    op.create_index("ix_report_approvals_reviewer", "report_approvals", ["reviewer"])
    op.create_index("ix_report_approvals_reviewed_at", "report_approvals", ["reviewed_at"])


def downgrade() -> None:
    op.drop_index("ix_report_approvals_reviewed_at", table_name="report_approvals")
    op.drop_index("ix_report_approvals_reviewer", table_name="report_approvals")
    op.drop_index("ix_report_approvals_state", table_name="report_approvals")
    op.drop_index("ix_report_approvals_snapshot_id", table_name="report_approvals")
    op.drop_table("report_approvals")

    op.drop_index("ix_report_quality_checks_checked_at", table_name="report_quality_checks")
    op.drop_index("ix_report_quality_checks_status", table_name="report_quality_checks")
    op.drop_index("ix_report_quality_checks_severity", table_name="report_quality_checks")
    op.drop_index("ix_report_quality_checks_check_code", table_name="report_quality_checks")
    op.drop_index("ix_report_quality_checks_snapshot_id", table_name="report_quality_checks")
    op.drop_table("report_quality_checks")

    op.drop_index("ix_report_audit_logs_event_at", table_name="report_audit_logs")
    op.drop_index("ix_report_audit_logs_actor", table_name="report_audit_logs")
    op.drop_index("ix_report_audit_logs_event_type", table_name="report_audit_logs")
    op.drop_index("ix_report_audit_logs_snapshot_id", table_name="report_audit_logs")
    op.drop_table("report_audit_logs")
