"""add report control plane

Revision ID: 0006_add_report_control_plane
Revises: 0005_add_report_governance
Create Date: 2026-04-21 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0006_add_report_control_plane"
down_revision = "0005_add_report_governance"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "report_policy_rules",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("rule_code", sa.String(length=100), nullable=False, unique=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("config", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_report_policy_rules_rule_code", "report_policy_rules", ["rule_code"])
    op.create_index("ix_report_policy_rules_enabled", "report_policy_rules", ["enabled"])

    op.create_table(
        "report_distributions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "snapshot_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("report_snapshots.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("state", sa.String(length=50), nullable=False, server_default="internal_draft"),
        sa.Column("released_by", sa.String(length=100), nullable=True),
        sa.Column("released_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("channel", sa.String(length=100), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
    )
    op.create_index("ix_report_distributions_snapshot_id", "report_distributions", ["snapshot_id"])
    op.create_index("ix_report_distributions_state", "report_distributions", ["state"])
    op.create_index("ix_report_distributions_released_at", "report_distributions", ["released_at"])

    op.create_table(
        "report_overrides",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "snapshot_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("report_snapshots.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("requested_action", sa.String(length=100), nullable=False),
        sa.Column("actor", sa.String(length=100), nullable=True),
        sa.Column("policy_code", sa.String(length=100), nullable=True),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("approved", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("requested_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_report_overrides_snapshot_id", "report_overrides", ["snapshot_id"])
    op.create_index("ix_report_overrides_requested_action", "report_overrides", ["requested_action"])
    op.create_index("ix_report_overrides_actor", "report_overrides", ["actor"])
    op.create_index("ix_report_overrides_policy_code", "report_overrides", ["policy_code"])
    op.create_index("ix_report_overrides_approved", "report_overrides", ["approved"])
    op.create_index("ix_report_overrides_requested_at", "report_overrides", ["requested_at"])


def downgrade() -> None:
    op.drop_index("ix_report_overrides_requested_at", table_name="report_overrides")
    op.drop_index("ix_report_overrides_approved", table_name="report_overrides")
    op.drop_index("ix_report_overrides_policy_code", table_name="report_overrides")
    op.drop_index("ix_report_overrides_actor", table_name="report_overrides")
    op.drop_index("ix_report_overrides_requested_action", table_name="report_overrides")
    op.drop_index("ix_report_overrides_snapshot_id", table_name="report_overrides")
    op.drop_table("report_overrides")

    op.drop_index("ix_report_distributions_released_at", table_name="report_distributions")
    op.drop_index("ix_report_distributions_state", table_name="report_distributions")
    op.drop_index("ix_report_distributions_snapshot_id", table_name="report_distributions")
    op.drop_table("report_distributions")

    op.drop_index("ix_report_policy_rules_enabled", table_name="report_policy_rules")
    op.drop_index("ix_report_policy_rules_rule_code", table_name="report_policy_rules")
    op.drop_table("report_policy_rules")
