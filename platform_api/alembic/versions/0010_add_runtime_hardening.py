"""add runtime hardening

Revision ID: 0010_add_runtime_hardening
Revises: 0009_add_outbound_hardening
Create Date: 2026-04-21 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0010_add_runtime_hardening"
down_revision = "0009_add_outbound_hardening"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "dead_letter_records",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("outbound_job_id", postgresql.UUID(as_uuid=True), nullable=False, unique=True),
        sa.Column("snapshot_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("channel_code", sa.String(length=100), nullable=False),
        sa.Column("group_code", sa.String(length=100), nullable=True),
        sa.Column("reason_code", sa.String(length=100), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_dead_letter_records_outbound_job_id", "dead_letter_records", ["outbound_job_id"])
    op.create_index("ix_dead_letter_records_snapshot_id", "dead_letter_records", ["snapshot_id"])
    op.create_index("ix_dead_letter_records_channel_code", "dead_letter_records", ["channel_code"])
    op.create_index("ix_dead_letter_records_group_code", "dead_letter_records", ["group_code"])
    op.create_index("ix_dead_letter_records_reason_code", "dead_letter_records", ["reason_code"])
    op.create_index("ix_dead_letter_records_created_at", "dead_letter_records", ["created_at"])

    op.create_table(
        "admin_recovery_actions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("outbound_job_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("action_type", sa.String(length=100), nullable=False),
        sa.Column("actor", sa.String(length=100), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("details", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_admin_recovery_actions_outbound_job_id", "admin_recovery_actions", ["outbound_job_id"])
    op.create_index("ix_admin_recovery_actions_action_type", "admin_recovery_actions", ["action_type"])
    op.create_index("ix_admin_recovery_actions_actor", "admin_recovery_actions", ["actor"])
    op.create_index("ix_admin_recovery_actions_created_at", "admin_recovery_actions", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_admin_recovery_actions_created_at", table_name="admin_recovery_actions")
    op.drop_index("ix_admin_recovery_actions_actor", table_name="admin_recovery_actions")
    op.drop_index("ix_admin_recovery_actions_action_type", table_name="admin_recovery_actions")
    op.drop_index("ix_admin_recovery_actions_outbound_job_id", table_name="admin_recovery_actions")
    op.drop_table("admin_recovery_actions")

    op.drop_index("ix_dead_letter_records_created_at", table_name="dead_letter_records")
    op.drop_index("ix_dead_letter_records_reason_code", table_name="dead_letter_records")
    op.drop_index("ix_dead_letter_records_group_code", table_name="dead_letter_records")
    op.drop_index("ix_dead_letter_records_channel_code", table_name="dead_letter_records")
    op.drop_index("ix_dead_letter_records_snapshot_id", table_name="dead_letter_records")
    op.drop_index("ix_dead_letter_records_outbound_job_id", table_name="dead_letter_records")
    op.drop_table("dead_letter_records")
