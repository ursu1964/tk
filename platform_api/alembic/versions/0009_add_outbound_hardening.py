"""add outbound hardening

Revision ID: 0009_add_outbound_hardening
Revises: 0008_add_report_outbound
Create Date: 2026-04-21 00:00:00.000000
"""

import uuid
from datetime import datetime, timezone

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0009_add_outbound_hardening"
down_revision = "0008_add_report_outbound"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "report_delivery_executions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("outbound_job_id", postgresql.UUID(as_uuid=True), nullable=False, index=True),
        sa.Column("provider", sa.String(length=100), nullable=False),
        sa.Column("execution_state", sa.String(length=50), nullable=False),
        sa.Column("provider_message_id", sa.String(length=255), nullable=True),
        sa.Column("duration_ms", sa.Integer(), nullable=True),
        sa.Column("error_code", sa.String(length=100), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("execution_metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("executed_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_report_delivery_executions_outbound_job_id", "report_delivery_executions", ["outbound_job_id"])
    op.create_index("ix_report_delivery_executions_provider", "report_delivery_executions", ["provider"])
    op.create_index("ix_report_delivery_executions_execution_state", "report_delivery_executions", ["execution_state"])
    op.create_index("ix_report_delivery_executions_provider_message_id", "report_delivery_executions", ["provider_message_id"])
    op.create_index("ix_report_delivery_executions_error_code", "report_delivery_executions", ["error_code"])
    op.create_index("ix_report_delivery_executions_executed_at", "report_delivery_executions", ["executed_at"])

    op.create_table(
        "outbound_idempotency_keys",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("outbound_job_id", postgresql.UUID(as_uuid=True), nullable=False, unique=True),
        sa.Column("idempotency_key", sa.String(length=255), nullable=False, unique=True),
        sa.Column("consumed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("consumed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_outbound_idempotency_keys_outbound_job_id", "outbound_idempotency_keys", ["outbound_job_id"])
    op.create_index("ix_outbound_idempotency_keys_idempotency_key", "outbound_idempotency_keys", ["idempotency_key"])
    op.create_index("ix_outbound_idempotency_keys_consumed", "outbound_idempotency_keys", ["consumed"])


def downgrade() -> None:
    op.drop_index("ix_outbound_idempotency_keys_consumed", table_name="outbound_idempotency_keys")
    op.drop_index("ix_outbound_idempotency_keys_idempotency_key", table_name="outbound_idempotency_keys")
    op.drop_index("ix_outbound_idempotency_keys_outbound_job_id", table_name="outbound_idempotency_keys")
    op.drop_table("outbound_idempotency_keys")

    op.drop_index("ix_report_delivery_executions_executed_at", table_name="report_delivery_executions")
    op.drop_index("ix_report_delivery_executions_error_code", table_name="report_delivery_executions")
    op.drop_index("ix_report_delivery_executions_provider_message_id", table_name="report_delivery_executions")
    op.drop_index("ix_report_delivery_executions_execution_state", table_name="report_delivery_executions")
    op.drop_index("ix_report_delivery_executions_provider", table_name="report_delivery_executions")
    op.drop_index("ix_report_delivery_executions_outbound_job_id", table_name="report_delivery_executions")
    op.drop_table("report_delivery_executions")
