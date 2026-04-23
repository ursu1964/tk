"""add report outbound plane

Revision ID: 0008_add_report_outbound
Revises: 0007_add_report_delivery_plane
Create Date: 2026-04-21 00:00:00.000000
"""

from datetime import datetime, timezone
import uuid

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from sqlalchemy import inspect

revision = "0008_add_report_outbound"
down_revision = "0007_add_report_delivery_plane"
branch_labels = None
depends_on = None


def _create_index_if_missing(index_name: str, table_name: str, columns: list[str]) -> None:
    bind = op.get_bind()
    existing_indexes = {index["name"] for index in inspect(bind).get_indexes(table_name)}
    if index_name not in existing_indexes:
        op.create_index(index_name, table_name, columns)


def upgrade() -> None:
    op.create_table(
        "notification_templates",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("template_code", sa.String(length=100), nullable=False, unique=True),
        sa.Column("channel_code", sa.String(length=100), nullable=False),
        sa.Column("subject_template", sa.Text(), nullable=False),
        sa.Column("body_template", sa.Text(), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("template_metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    _create_index_if_missing("ix_notification_templates_template_code", "notification_templates", ["template_code"])
    _create_index_if_missing("ix_notification_templates_channel_code", "notification_templates", ["channel_code"])
    _create_index_if_missing("ix_notification_templates_enabled", "notification_templates", ["enabled"])

    op.create_table(
        "report_outbound_jobs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("snapshot_id", postgresql.UUID(as_uuid=True), nullable=False, index=True),
        sa.Column("channel_code", sa.String(length=100), nullable=False),
        sa.Column("group_code", sa.String(length=100), nullable=True),
        sa.Column("state", sa.String(length=50), nullable=False, server_default="queued"),
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_retries", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.Column("next_retry_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    _create_index_if_missing("ix_report_outbound_jobs_snapshot_id", "report_outbound_jobs", ["snapshot_id"])
    _create_index_if_missing("ix_report_outbound_jobs_channel_code", "report_outbound_jobs", ["channel_code"])
    _create_index_if_missing("ix_report_outbound_jobs_group_code", "report_outbound_jobs", ["group_code"])
    _create_index_if_missing("ix_report_outbound_jobs_state", "report_outbound_jobs", ["state"])
    _create_index_if_missing("ix_report_outbound_jobs_next_retry_at", "report_outbound_jobs", ["next_retry_at"])
    _create_index_if_missing("ix_report_outbound_jobs_created_at", "report_outbound_jobs", ["created_at"])
    _create_index_if_missing("ix_report_outbound_jobs_updated_at", "report_outbound_jobs", ["updated_at"])

    op.create_table(
        "report_publish_records",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("snapshot_id", postgresql.UUID(as_uuid=True), nullable=False, index=True),
        sa.Column("publish_target", sa.String(length=100), nullable=False),
        sa.Column("publish_url", sa.Text(), nullable=False),
        sa.Column("published_by", sa.String(length=100), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
    )
    _create_index_if_missing("ix_report_publish_records_snapshot_id", "report_publish_records", ["snapshot_id"])
    _create_index_if_missing("ix_report_publish_records_publish_target", "report_publish_records", ["publish_target"])
    _create_index_if_missing("ix_report_publish_records_published_by", "report_publish_records", ["published_by"])
    _create_index_if_missing("ix_report_publish_records_published_at", "report_publish_records", ["published_at"])

    op.bulk_insert(
        sa.table(
            "notification_templates",
            sa.column("id", postgresql.UUID(as_uuid=True)),
            sa.column("template_code", sa.String()),
            sa.column("channel_code", sa.String()),
            sa.column("subject_template", sa.Text()),
            sa.column("body_template", sa.Text()),
            sa.column("enabled", sa.Boolean()),
            sa.column("template_metadata", postgresql.JSONB(astext_type=sa.Text())),
            sa.column("created_at", sa.DateTime(timezone=True)),
        ),
        [
            {
                "id": uuid.UUID("33333333-3333-3333-3333-333333333301"),
                "template_code": "executive_summary_email",
                "channel_code": "email_digest",
                "subject_template": "[Report] {title} - Risk {risk_level}",
                "body_template": "<h1>{title}</h1><p>{headline}</p><p>Predicted breaches: {predicted_breaches}</p>",
                "enabled": True,
                "template_metadata": {"kind": "email", "audience": "executive"},
                "created_at": datetime.now(timezone.utc),
            },
            {
                "id": uuid.UUID("33333333-3333-3333-3333-333333333302"),
                "template_code": "ops_review_email",
                "channel_code": "ops_review_queue",
                "subject_template": "[Ops Review] {title}",
                "body_template": "<h1>{title}</h1><p>Growth risk: {growth_risk}</p>",
                "enabled": True,
                "template_metadata": {"kind": "email", "audience": "ops"},
                "created_at": datetime.now(timezone.utc),
            },
            {
                "id": uuid.UUID("33333333-3333-3333-3333-333333333303"),
                "template_code": "management_briefing_email",
                "channel_code": "management_briefing",
                "subject_template": "[Management Briefing] {title}",
                "body_template": "<h1>{title}</h1><p>{headline}</p>",
                "enabled": True,
                "template_metadata": {"kind": "email", "audience": "management"},
                "created_at": datetime.now(timezone.utc),
            },
            {
                "id": uuid.UUID("33333333-3333-3333-3333-333333333304"),
                "template_code": "portal_publish_notification",
                "channel_code": "internal_portal",
                "subject_template": "[Portal Publish] {title}",
                "body_template": "<h1>{title}</h1><p>Published to portal.</p>",
                "enabled": True,
                "template_metadata": {"kind": "portal", "audience": "internal"},
                "created_at": datetime.now(timezone.utc),
            },
        ],
    )


def downgrade() -> None:
    op.drop_index("ix_report_publish_records_published_at", table_name="report_publish_records")
    op.drop_index("ix_report_publish_records_published_by", table_name="report_publish_records")
    op.drop_index("ix_report_publish_records_publish_target", table_name="report_publish_records")
    op.drop_index("ix_report_publish_records_snapshot_id", table_name="report_publish_records")
    op.drop_table("report_publish_records")

    op.drop_index("ix_report_outbound_jobs_updated_at", table_name="report_outbound_jobs")
    op.drop_index("ix_report_outbound_jobs_created_at", table_name="report_outbound_jobs")
    op.drop_index("ix_report_outbound_jobs_next_retry_at", table_name="report_outbound_jobs")
    op.drop_index("ix_report_outbound_jobs_state", table_name="report_outbound_jobs")
    op.drop_index("ix_report_outbound_jobs_group_code", table_name="report_outbound_jobs")
    op.drop_index("ix_report_outbound_jobs_channel_code", table_name="report_outbound_jobs")
    op.drop_index("ix_report_outbound_jobs_snapshot_id", table_name="report_outbound_jobs")
    op.drop_table("report_outbound_jobs")

    op.drop_index("ix_notification_templates_enabled", table_name="notification_templates")
    op.drop_index("ix_notification_templates_channel_code", table_name="notification_templates")
    op.drop_index("ix_notification_templates_template_code", table_name="notification_templates")
    op.drop_table("notification_templates")
