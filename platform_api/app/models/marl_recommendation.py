from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class MarlRecommendation(Base):
    __tablename__ = "marl_recommendations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    analysis_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    scenario_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    policy_version_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    target_node_id = Column(String(255), nullable=False, index=True)
    proposed_action = Column(String(100), nullable=False, index=True)
    rationale = Column(JSONB, nullable=False, default=dict)
    risk_level = Column(String(50), nullable=False, index=True)
    status = Column(String(50), nullable=False, default="ready", index=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    score = Column(Float, nullable=True, default=0.0)
