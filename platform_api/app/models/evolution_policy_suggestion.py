from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class EvolutionPolicySuggestion(Base):
    __tablename__ = "evolution_policy_suggestions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    component = Column(String(100), nullable=False, index=True)
    suggestion_code = Column(String(100), nullable=False, unique=True, index=True)
    suggestion = Column(Text, nullable=False)
    expected_gain = Column(Float, nullable=False, default=0.0)
    risk = Column(String(50), nullable=False, default="low", index=True)
    status = Column(String(50), nullable=False, default="pending", index=True)
    context = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    decided_at = Column(DateTime(timezone=True), nullable=True, index=True)
    decided_by = Column(String(100), nullable=True)
    decision_note = Column(Text, nullable=True)
