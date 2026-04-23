"""add tenant isolation

Revision ID: 0023_add_tenant_isolation
Revises: 0022_add_job_queue_lifecycle
Create Date: 2026-04-21 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0023_add_tenant_isolation"
down_revision = "0022_add_job_queue_lifecycle"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tenants",
        sa.Column("tenant_id", sa.String(length=100), primary_key=True),
        sa.Column("display_name", sa.String(length=255), nullable=False),
        sa.Column("environment", sa.String(length=50), nullable=False, server_default="local"),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="active"),
        sa.Column("config", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )
    op.execute(
        sa.text(
            """
            INSERT INTO tenants (tenant_id, display_name, environment, status, config, notes, created_at, updated_at)
            VALUES ('default', 'Default Tenant', 'local', 'active', '{}'::jsonb, 'Auto-seeded default tenant', NOW(), NOW())
            ON CONFLICT (tenant_id) DO NOTHING
            """
        )
    )

    tables = [
        ("incidents", sa.String(length=100)),
        ("metrics_timeseries", sa.String(length=100)),
        ("simulation_runs", sa.String(length=100)),
        ("job_queue", sa.Text()),
        ("autonomy_action_events", sa.String(length=100)),
        ("approval_queue", sa.String(length=100)),
        ("autonomy_policy_tuning_snapshots", sa.String(length=100)),
        ("report_policy_rules", sa.String(length=100)),
        ("report_overrides", sa.String(length=100)),
    ]

    for table_name, column_type in tables:
        op.add_column(table_name, sa.Column("tenant_id", column_type, nullable=False, server_default="default"))
        op.create_index(f"idx_{table_name}_tenant_id", table_name, ["tenant_id"])

    bind = op.get_bind()
    inspector = sa.inspect(bind)
    incidents_unique_constraints = {constraint["name"] for constraint in inspector.get_unique_constraints("incidents")}
    op.execute(sa.text('ALTER TABLE incidents DROP CONSTRAINT IF EXISTS uq_incidents_number'))
    if "uq_incidents_tenant_number" not in incidents_unique_constraints:
        op.create_unique_constraint("uq_incidents_tenant_number", "incidents", ["tenant_id", "number"])

    report_policy_rule_constraints = {constraint["name"] for constraint in inspector.get_unique_constraints("report_policy_rules")}
    if "uq_report_policy_rules_tenant_rule_code" not in report_policy_rule_constraints:
        op.create_unique_constraint("uq_report_policy_rules_tenant_rule_code", "report_policy_rules", ["tenant_id", "rule_code"])


def downgrade() -> None:
    op.drop_constraint("uq_report_policy_rules_tenant_rule_code", "report_policy_rules", type_="unique")
    op.drop_constraint("uq_incidents_tenant_number", "incidents", type_="unique")
    op.create_unique_constraint("uq_incidents_number", "incidents", ["number"])

    tables = [
        "report_overrides",
        "report_policy_rules",
        "autonomy_policy_tuning_snapshots",
        "approval_queue",
        "autonomy_action_events",
        "job_queue",
        "simulation_runs",
        "metrics_timeseries",
        "incidents",
    ]
    for table_name in tables:
        op.drop_index(f"idx_{table_name}_tenant_id", table_name=table_name)
        op.drop_column(table_name, "tenant_id")

    op.drop_table("tenants")
