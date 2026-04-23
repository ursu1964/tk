from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text

from app.core.database import Base


class EvolutionGuardrail(Base):
    __tablename__ = "evolution_guardrails"

    name = Column(String(100), primary_key=True)
    description = Column(Text, nullable=False)
    severity = Column(String(50), nullable=False, default="hard")
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
