from __future__ import annotations

import uuid
from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class EventIncidentLink(Base):
    __tablename__ = "event_incident_links"
    __table_args__ = (
        UniqueConstraint("event_id", "incident_id", name="uq_event_incident"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    incident_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("incidents.sys_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    event: Mapped["Event"] = relationship("Event", back_populates="incident_links")
    incident: Mapped["Incident"] = relationship("Incident", back_populates="event_links")
