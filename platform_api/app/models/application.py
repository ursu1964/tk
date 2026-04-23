from __future__ import annotations

from typing import Optional

import uuid

from sqlalchemy import DateTime, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    tier: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    owner: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    created_at: Mapped[Optional[DateTime]] = mapped_column(DateTime(timezone=True), nullable=True)

    incident_links: Mapped[list["IncidentApplicationLink"]] = relationship(
        "IncidentApplicationLink",
        back_populates="application",
        cascade="all, delete-orphan",
    )
    server_links: Mapped[list["ServerApplicationLink"]] = relationship(
        "ServerApplicationLink",
        back_populates="application",
        cascade="all, delete-orphan",
    )
