from __future__ import annotations

from typing import Optional

import uuid
from sqlalchemy import DateTime, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Server(Base):
    __tablename__ = "servers"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    hostname: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    environment: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    created_at: Mapped[Optional[DateTime]] = mapped_column(DateTime(timezone=True), nullable=True)

    incident_links: Mapped[list["IncidentServerLink"]] = relationship(
        "IncidentServerLink",
        back_populates="server",
        cascade="all, delete-orphan",
    )
    application_links: Mapped[list["ServerApplicationLink"]] = relationship(
        "ServerApplicationLink",
        back_populates="server",
        cascade="all, delete-orphan",
    )
