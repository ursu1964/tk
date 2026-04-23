from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class MarlShadowDecision(Base):
    __tablename__ = "marl_shadow_decisions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    recommendation_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    baseline_action = Column(String(100), nullable=False, index=True)
    marl_action = Column(String(100), nullable=False, index=True)
    actual_outcome = Column(JSONB, nullable=False, default=dict)
    comparison = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)

