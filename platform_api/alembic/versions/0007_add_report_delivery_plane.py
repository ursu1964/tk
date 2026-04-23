"""add report delivery plane

Revision ID: 0007_add_report_delivery_plane
Revises: 0006_add_report_control_plane
Create Date: 2026-04-21 00:00:00.000000
"""

from alembic import op
from datetime import datetime, timezone
import uuid
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0007_add_report_delivery_plane"
down_revision = "0006_add_report_control_plane"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "report_channels",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("channel_code", sa.String(length=100), nullable=False, unique=True),
        sa.Column("display_name", sa.String(length=255), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_report_channels_channel_code", "report_channels", ["channel_code"])
    op.create_index("ix_report_channels_enabled", "report_channels", ["enabled"])

    op.create_table(
        "report_recipient_groups",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("group_code", sa.String(length=100), nullable=False, unique=True),
        sa.Column("display_name", sa.String(length=255), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("allowed_channels", postgresql.ARRAY(sa.String()), nullable=False, server_default=sa.text("'{}'::text[]")),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_report_recipient_groups_group_code", "report_recipient_groups", ["group_code"])
    op.create_index("ix_report_recipient_groups_enabled", "report_recipient_groups", ["enabled"])

    op.create_table(
        "report_delivery_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "snapshot_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("report_snapshots.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("channel_code", sa.String(length=100), nullable=False),
        sa.Column("group_code", sa.String(length=100), nullable=False),
        sa.Column("delivery_state", sa.String(length=50), nullable=False, server_default="queued"),
        sa.Column("actor", sa.String(length=100), nullable=True),
        sa.Column("attempted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("delivered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("details", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("note", sa.Text(), nullable=True),
    )
    op.create_index("ix_report_delivery_logs_snapshot_id", "report_delivery_logs", ["snapshot_id"])
    op.create_index("ix_report_delivery_logs_channel_code", "report_delivery_logs", ["channel_code"])
    op.create_index("ix_report_delivery_logs_group_code", "report_delivery_logs", ["group_code"])
    op.create_index("ix_report_delivery_logs_delivery_state", "report_delivery_logs", ["delivery_state"])
    op.create_index("ix_report_delivery_logs_actor", "report_delivery_logs", ["actor"])
    op.create_index("ix_report_delivery_logs_attempted_at", "report_delivery_logs", ["attempted_at"])
    op.create_index("ix_report_delivery_logs_delivered_at", "report_delivery_logs", ["delivered_at"])

    op.create_table(
        "report_release_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "snapshot_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("report_snapshots.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("actor", sa.String(length=100), nullable=True),
        sa.Column("release_state", sa.String(length=50), nullable=False),
        sa.Column("channel_codes", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("group_codes", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("released_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
    )
    op.create_index("ix_report_release_logs_snapshot_id", "report_release_logs", ["snapshot_id"])
    op.create_index("ix_report_release_logs_actor", "report_release_logs", ["actor"])
    op.create_index("ix_report_release_logs_release_state", "report_release_logs", ["release_state"])
    op.create_index("ix_report_release_logs_released_at", "report_release_logs", ["released_at"])

    op.bulk_insert(
        sa.table(
            "report_channels",
            sa.column("id", postgresql.UUID(as_uuid=True)),
            sa.column("channel_code", sa.String()),
            sa.column("display_name", sa.String()),
            sa.column("enabled", sa.Boolean()),
            sa.column("description", sa.Text()),
            sa.column("created_at", sa.DateTime(timezone=True)),
        ),
        [
            {
                "id": uuid.UUID("11111111-1111-1111-1111-111111111101"),
                "channel_code": "internal_portal",
                "display_name": "Internal Portal",
                "enabled": True,
                "description": "Portal publishing for internal stakeholders.",
                "created_at": datetime.now(timezone.utc),
            },
            {
                "id": uuid.UUID("11111111-1111-1111-1111-111111111102"),
                "channel_code": "email_digest",
                "display_name": "Email Digest",
                "enabled": True,
                "description": "Digest delivery to subscribed recipients.",
                "created_at": datetime.now(timezone.utc),
            },
            {
                "id": uuid.UUID("11111111-1111-1111-1111-111111111103"),
                "channel_code": "ops_review_queue",
                "display_name": "Ops Review Queue",
                "enabled": True,
                "description": "Queued for operations review.",
                "created_at": datetime.now(timezone.utc),
            },
            {
                "id": uuid.UUID("11111111-1111-1111-1111-111111111104"),
                "channel_code": "management_briefing",
                "display_name": "Management Briefing",
                "enabled": True,
                "description": "Distribution for management briefings.",
                "created_at": datetime.now(timezone.utc),
            },
            {
                "id": uuid.UUID("11111111-1111-1111-1111-111111111105"),
                "channel_code": "export_package",
                "display_name": "Export Package",
                "enabled": True,
                "description": "Printable export package delivery.",
                "created_at": datetime.now(timezone.utc),
            },
        ],
    )

    op.bulk_insert(
        sa.table(
            "report_recipient_groups",
            sa.column("id", postgresql.UUID(as_uuid=True)),
            sa.column("group_code", sa.String()),
            sa.column("display_name", sa.String()),
            sa.column("enabled", sa.Boolean()),
            sa.column("allowed_channels", postgresql.ARRAY(sa.String())),
            sa.column("description", sa.Text()),
            sa.column("created_at", sa.DateTime(timezone=True)),
        ),
        [
            {
                "id": uuid.UUID("22222222-2222-2222-2222-222222222201"),
                "group_code": "ops_team",
                "display_name": "Operations Team",
                "enabled": True,
                "allowed_channels": ["internal_portal", "ops_review_queue"],
                "description": "Core operations delivery group.",
                "created_at": datetime.now(timezone.utc),
            },
            {
                "id": uuid.UUID("22222222-2222-2222-2222-222222222202"),
                "group_code": "incident_managers",
                "display_name": "Incident Managers",
                "enabled": True,
                "allowed_channels": ["internal_portal", "ops_review_queue", "email_digest"],
                "description": "Incident management distribution.",
                "created_at": datetime.now(timezone.utc),
            },
            {
                "id": uuid.UUID("22222222-2222-2222-2222-222222222203"),
                "group_code": "service_owners",
                "display_name": "Service Owners",
                "enabled": True,
                "allowed_channels": ["internal_portal", "email_digest"],
                "description": "Service ownership communication group.",
                "created_at": datetime.now(timezone.utc),
            },
            {
                "id": uuid.UUID("22222222-2222-2222-2222-222222222204"),
                "group_code": "platform_leadership",
                "display_name": "Platform Leadership",
                "enabled": True,
                "allowed_channels": ["management_briefing", "email_digest", "export_package"],
                "description": "Leadership briefing group.",
                "created_at": datetime.now(timezone.utc),
            },
            {
                "id": uuid.UUID("22222222-2222-2222-2222-222222222205"),
                "group_code": "executive_review",
                "display_name": "Executive Review",
                "enabled": True,
                "allowed_channels": ["management_briefing", "export_package"],
                "description": "Executive review distribution group.",
                "created_at": datetime.now(timezone.utc),
            },
        ],
    )


def downgrade() -> None:
    op.drop_index("ix_report_release_logs_released_at", table_name="report_release_logs")
    op.drop_index("ix_report_release_logs_release_state", table_name="report_release_logs")
    op.drop_index("ix_report_release_logs_actor", table_name="report_release_logs")
    op.drop_index("ix_report_release_logs_snapshot_id", table_name="report_release_logs")
    op.drop_table("report_release_logs")

    op.drop_index("ix_report_delivery_logs_delivered_at", table_name="report_delivery_logs")
    op.drop_index("ix_report_delivery_logs_attempted_at", table_name="report_delivery_logs")
    op.drop_index("ix_report_delivery_logs_actor", table_name="report_delivery_logs")
    op.drop_index("ix_report_delivery_logs_delivery_state", table_name="report_delivery_logs")
    op.drop_index("ix_report_delivery_logs_group_code", table_name="report_delivery_logs")
    op.drop_index("ix_report_delivery_logs_channel_code", table_name="report_delivery_logs")
    op.drop_index("ix_report_delivery_logs_snapshot_id", table_name="report_delivery_logs")
    op.drop_table("report_delivery_logs")

    op.drop_index("ix_report_recipient_groups_enabled", table_name="report_recipient_groups")
    op.drop_index("ix_report_recipient_groups_group_code", table_name="report_recipient_groups")
    op.drop_table("report_recipient_groups")

    op.drop_index("ix_report_channels_enabled", table_name="report_channels")
    op.drop_index("ix_report_channels_channel_code", table_name="report_channels")
    op.drop_table("report_channels")
