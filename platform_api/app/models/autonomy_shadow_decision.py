from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class AutonomyShadowDecision(Base):
    __tablename__ = "autonomy_shadow_decisions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(String(100), nullable=False, default="default", index=True)
    incident_id = Column(String(100), nullable=False, index=True)
    action = Column(String(100), nullable=False, index=True)
    decision_kind = Column(String(50), nullable=False, default="preview", index=True)
    mode = Column(String(50), nullable=False, default="shadow", index=True)
    status = Column(String(50), nullable=False, index=True)
    rank = Column(Integer, nullable=False, default=0)
    score = Column(Float, nullable=False, default=0.0)
    confidence = Column(Float, nullable=False, default=0.0)
    policy_result = Column(String(50), nullable=True, index=True)
    approval_required = Column(Boolean, nullable=False, default=False)
    advisory_only = Column(Boolean, nullable=False, default=True)
    reason = Column(Text, nullable=False)
    context = Column(JSONB, nullable=False, default=dict)
    decision = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
