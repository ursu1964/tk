"""init core models

Revision ID: 0001_initial
Revises:
Create Date: 2026-04-21 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "incidents",
        sa.Column("sys_id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("number", sa.String(length=50), nullable=False),
        sa.Column("sys_created_on", sa.DateTime(timezone=True), nullable=True),
        sa.Column("sys_created_by", sa.String(length=100), nullable=True),
        sa.Column("sys_updated_on", sa.DateTime(timezone=True), nullable=True),
        sa.Column("sys_updated_by", sa.String(length=100), nullable=True),
        sa.Column("category", sa.String(length=50), nullable=True),
        sa.Column("subcategory", sa.String(length=50), nullable=True),
        sa.Column("business_service", sa.String(length=255), nullable=True),
        sa.Column("service_offering", sa.String(length=255), nullable=True),
        sa.Column("cmdb_ci", sa.String(length=255), nullable=True),
        sa.Column("assignment_group", sa.String(length=255), nullable=True),
        sa.Column("assigned_to", sa.String(length=255), nullable=True),
        sa.Column("state", sa.String(length=50), nullable=True),
        sa.Column("incident_state", sa.String(length=50), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("reopen_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("impact", sa.Integer(), nullable=True),
        sa.Column("urgency", sa.Integer(), nullable=True),
        sa.Column("priority", sa.Integer(), nullable=True),
        sa.Column("short_description", sa.Text(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("work_notes", sa.Text(), nullable=True),
        sa.Column("comments", sa.Text(), nullable=True),
        sa.Column("close_notes", sa.Text(), nullable=True),
        sa.Column("close_code", sa.String(length=50), nullable=True),
        sa.Column("opened_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("due_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("sla_due", sa.DateTime(timezone=True), nullable=True),
        sa.Column("business_duration", sa.Integer(), nullable=True),
        sa.Column("calendar_duration", sa.Integer(), nullable=True),
        sa.Column("parent_incident", sa.String(length=50), nullable=True),
        sa.Column("problem_id", sa.String(length=50), nullable=True),
        sa.Column("change_request", sa.String(length=50), nullable=True),
        sa.Column("caused_by", sa.String(length=255), nullable=True),
        sa.Column("related_records", sa.Text(), nullable=True),
        sa.Column("correlation_id", sa.String(length=100), nullable=True),
        sa.Column("correlation_display", sa.String(length=255), nullable=True),
        sa.Column("u_alert_id", sa.String(length=100), nullable=True),
        sa.Column("u_source_system", sa.String(length=100), nullable=True),
        sa.UniqueConstraint("number", name="uq_incidents_number"),
    )
    op.create_index("ix_incidents_number", "incidents", ["number"])
    op.create_index("ix_incidents_category", "incidents", ["category"])
    op.create_index("ix_incidents_cmdb_ci", "incidents", ["cmdb_ci"])
    op.create_index("ix_incidents_state", "incidents", ["state"])
    op.create_index("ix_incidents_priority", "incidents", ["priority"])
    op.create_index("ix_incidents_opened_at", "incidents", ["opened_at"])
    op.create_index("ix_incidents_correlation_id", "incidents", ["correlation_id"])
    op.create_index("ix_incidents_u_alert_id", "incidents", ["u_alert_id"])
    op.create_index("ix_incidents_u_source_system", "incidents", ["u_source_system"])

    op.create_table(
        "applications",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("tier", sa.String(length=50), nullable=True),
        sa.Column("owner", sa.String(length=100), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("name", name="uq_applications_name"),
    )
    op.create_index("ix_applications_name", "applications", ["name"])
    op.create_index("ix_applications_tier", "applications", ["tier"])

    op.create_table(
        "servers",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("hostname", sa.String(length=255), nullable=False),
        sa.Column("ip_address", sa.String(length=50), nullable=True),
        sa.Column("environment", sa.String(length=50), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("hostname", name="uq_servers_hostname"),
    )
    op.create_index("ix_servers_hostname", "servers", ["hostname"])
    op.create_index("ix_servers_ip_address", "servers", ["ip_address"])
    op.create_index("ix_servers_environment", "servers", ["environment"])

    op.create_table(
        "events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("event_time", sa.DateTime(timezone=True), nullable=True),
        sa.Column("source", sa.String(length=100), nullable=True),
        sa.Column("severity", sa.String(length=50), nullable=True),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("correlation_id", sa.String(length=100), nullable=True),
        sa.Column("cmdb_ci", sa.String(length=255), nullable=True),
    )
    op.create_index("ix_events_event_time", "events", ["event_time"])
    op.create_index("ix_events_source", "events", ["source"])
    op.create_index("ix_events_severity", "events", ["severity"])
    op.create_index("ix_events_correlation_id", "events", ["correlation_id"])
    op.create_index("ix_events_cmdb_ci", "events", ["cmdb_ci"])

    op.create_table(
        "incident_server_links",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("incident_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("server_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.UniqueConstraint("incident_id", "server_id", name="uq_incident_server"),
        sa.ForeignKeyConstraint(
            ["incident_id"],
            ["incidents.sys_id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["server_id"],
            ["servers.id"],
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_incident_server_links_incident_id", "incident_server_links", ["incident_id"])
    op.create_index("ix_incident_server_links_server_id", "incident_server_links", ["server_id"])

    op.create_table(
        "incident_application_links",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("incident_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("application_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.UniqueConstraint("incident_id", "application_id", name="uq_incident_application"),
        sa.ForeignKeyConstraint(
            ["incident_id"],
            ["incidents.sys_id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["application_id"],
            ["applications.id"],
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_incident_application_links_incident_id", "incident_application_links", ["incident_id"])
    op.create_index("ix_incident_application_links_application_id", "incident_application_links", ["application_id"])

    op.create_table(
        "event_incident_links",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("event_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("incident_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.UniqueConstraint("event_id", "incident_id", name="uq_event_incident"),
        sa.ForeignKeyConstraint(
            ["event_id"],
            ["events.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["incident_id"],
            ["incidents.sys_id"],
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_event_incident_links_event_id", "event_incident_links", ["event_id"])
    op.create_index("ix_event_incident_links_incident_id", "event_incident_links", ["incident_id"])

    op.create_table(
        "server_application_links",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("server_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("application_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.UniqueConstraint("server_id", "application_id", name="uq_server_application"),
        sa.ForeignKeyConstraint(
            ["server_id"],
            ["servers.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["application_id"],
            ["applications.id"],
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_server_application_links_server_id", "server_application_links", ["server_id"])
    op.create_index("ix_server_application_links_application_id", "server_application_links", ["application_id"])


def downgrade() -> None:
    op.drop_index("ix_server_application_links_application_id", table_name="server_application_links")
    op.drop_index("ix_server_application_links_server_id", table_name="server_application_links")
    op.drop_table("server_application_links")

    op.drop_index("ix_event_incident_links_incident_id", table_name="event_incident_links")
    op.drop_index("ix_event_incident_links_event_id", table_name="event_incident_links")
    op.drop_table("event_incident_links")

    op.drop_index("ix_incident_application_links_application_id", table_name="incident_application_links")
    op.drop_index("ix_incident_application_links_incident_id", table_name="incident_application_links")
    op.drop_table("incident_application_links")

    op.drop_index("ix_incident_server_links_server_id", table_name="incident_server_links")
    op.drop_index("ix_incident_server_links_incident_id", table_name="incident_server_links")
    op.drop_table("incident_server_links")

    op.drop_index("ix_events_cmdb_ci", table_name="events")
    op.drop_index("ix_events_correlation_id", table_name="events")
    op.drop_index("ix_events_severity", table_name="events")
    op.drop_index("ix_events_source", table_name="events")
    op.drop_index("ix_events_event_time", table_name="events")
    op.drop_table("events")

    op.drop_index("ix_servers_environment", table_name="servers")
    op.drop_index("ix_servers_ip_address", table_name="servers")
    op.drop_index("ix_servers_hostname", table_name="servers")
    op.drop_table("servers")

    op.drop_index("ix_applications_tier", table_name="applications")
    op.drop_index("ix_applications_name", table_name="applications")
    op.drop_table("applications")

    op.drop_index("ix_incidents_u_source_system", table_name="incidents")
    op.drop_index("ix_incidents_u_alert_id", table_name="incidents")
    op.drop_index("ix_incidents_correlation_id", table_name="incidents")
    op.drop_index("ix_incidents_opened_at", table_name="incidents")
    op.drop_index("ix_incidents_priority", table_name="incidents")
    op.drop_index("ix_incidents_state", table_name="incidents")
    op.drop_index("ix_incidents_cmdb_ci", table_name="incidents")
    op.drop_index("ix_incidents_category", table_name="incidents")
    op.drop_index("ix_incidents_number", table_name="incidents")
    op.drop_table("incidents")
