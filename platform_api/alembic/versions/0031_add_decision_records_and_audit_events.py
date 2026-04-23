"""add decision records and audit events

Revision ID: 0031_add_decision_records_and_audit_events
Revises: 0030_add_predictive_hybrid_reasoning
Create Date: 2026-04-22 02:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "0031_add_decision_records_and_audit_events"
down_revision = "0030_add_predictive_hybrid_reasoning"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "decision_records",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("incident_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("tenant_id", sa.Text(), nullable=False, server_default=sa.text("'default'")),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False, server_default=sa.text("0.0")),
        sa.Column("model", sa.String(length=100), nullable=False, server_default=sa.text("'rl+swarm'")),
        sa.Column("status", sa.String(length=50), nullable=False, server_default=sa.text("'recorded'")),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("alternatives", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("policy", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("inputs", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("output", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("trace_id", sa.Text(), nullable=True),
        sa.Column("correlation_id", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index(op.f("ix_decision_records_incident_id"), "decision_records", ["incident_id"], unique=False)
    op.create_index(op.f("ix_decision_records_tenant_id"), "decision_records", ["tenant_id"], unique=False)
    op.create_index(op.f("ix_decision_records_action"), "decision_records", ["action"], unique=False)
    op.create_index(op.f("ix_decision_records_status"), "decision_records", ["status"], unique=False)
    op.create_index(op.f("ix_decision_records_correlation_id"), "decision_records", ["correlation_id"], unique=False)
    op.create_index(op.f("ix_decision_records_created_at"), "decision_records", ["created_at"], unique=False)
    op.alter_column("decision_records", "tenant_id", server_default=None)
    op.alter_column("decision_records", "confidence", server_default=None)
    op.alter_column("decision_records", "model", server_default=None)
    op.alter_column("decision_records", "status", server_default=None)
    op.alter_column("decision_records", "alternatives", server_default=None)
    op.alter_column("decision_records", "policy", server_default=None)
    op.alter_column("decision_records", "inputs", server_default=None)
    op.alter_column("decision_records", "output", server_default=None)

    op.create_table(
        "audit_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("incident_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("event_type", sa.String(length=100), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("correlation_id", sa.Text(), nullable=True),
        sa.Column("trace_id", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index(op.f("ix_audit_events_incident_id"), "audit_events", ["incident_id"], unique=False)
    op.create_index(op.f("ix_audit_events_event_type"), "audit_events", ["event_type"], unique=False)
    op.create_index(op.f("ix_audit_events_correlation_id"), "audit_events", ["correlation_id"], unique=False)
    op.create_index(op.f("ix_audit_events_created_at"), "audit_events", ["created_at"], unique=False)
    op.alter_column("audit_events", "payload", server_default=None)


def downgrade() -> None:
    op.drop_index(op.f("ix_audit_events_created_at"), table_name="audit_events")
    op.drop_index(op.f("ix_audit_events_correlation_id"), table_name="audit_events")
    op.drop_index(op.f("ix_audit_events_event_type"), table_name="audit_events")
    op.drop_index(op.f("ix_audit_events_incident_id"), table_name="audit_events")
    op.drop_table("audit_events")

    op.drop_index(op.f("ix_decision_records_created_at"), table_name="decision_records")
    op.drop_index(op.f("ix_decision_records_correlation_id"), table_name="decision_records")
    op.drop_index(op.f("ix_decision_records_status"), table_name="decision_records")
    op.drop_index(op.f("ix_decision_records_action"), table_name="decision_records")
    op.drop_index(op.f("ix_decision_records_tenant_id"), table_name="decision_records")
    op.drop_index(op.f("ix_decision_records_incident_id"), table_name="decision_records")
    op.drop_table("decision_records")

