"""add event server links

Revision ID: 0003_add_event_server_links
Revises: 0002_add_audit_logs
Create Date: 2026-04-21 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0003_add_event_server_links"
down_revision = "0002_add_audit_logs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "event_server_links",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("event_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("server_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.UniqueConstraint("event_id", "server_id", name="uq_event_server"),
        sa.ForeignKeyConstraint(
            ["event_id"],
            ["events.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["server_id"],
            ["servers.id"],
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_event_server_links_event_id", "event_server_links", ["event_id"])
    op.create_index("ix_event_server_links_server_id", "event_server_links", ["server_id"])


def downgrade() -> None:
    op.drop_index("ix_event_server_links_server_id", table_name="event_server_links")
    op.drop_index("ix_event_server_links_event_id", table_name="event_server_links")
    op.drop_table("event_server_links")
