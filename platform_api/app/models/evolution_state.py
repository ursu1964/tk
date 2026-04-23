from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Integer, String

from app.core.database import Base


class EvolutionState(Base):
    __tablename__ = "evolution_state"

    name = Column(String(100), primary_key=True)
    enabled = Column(Boolean, nullable=False, default=True, index=True)
    version = Column(String(100), nullable=False, default="v1", index=True)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    note = Column(String(255), nullable=True)
