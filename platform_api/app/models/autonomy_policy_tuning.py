from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class AutonomyPolicyTuning(Base):
    __tablename__ = "autonomy_policy_tuning_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(String(100), nullable=False, default="default", index=True)
    action = Column(String(100), nullable=False, index=True)
    base_score = Column(Float, nullable=False, default=0.0)
    tuned_score = Column(Float, nullable=False, default=0.0, index=True)
    tuning_factor = Column(Float, nullable=False, default=1.0)
    evidence = Column(JSONB, nullable=False, default=dict)
    note = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
