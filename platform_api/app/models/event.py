from __future__ import annotations

import uuid
from typing import Optional
from sqlalchemy import DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Event(Base):
    __tablename__ = "events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_time: Mapped[Optional[DateTime]] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    source: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    severity: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    correlation_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    cmdb_ci: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)

    incident_links: Mapped[list["EventIncidentLink"]] = relationship(
        "EventIncidentLink",
        back_populates="event",
        cascade="all, delete-orphan",
    )
