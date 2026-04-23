from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class SimulationRun(Base):
    __tablename__ = "simulation_runs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(String(100), nullable=False, default="default", index=True)
    scenario_code = Column(String(100), nullable=False, index=True)
    policy_code = Column(String(100), nullable=True, index=True)
    chaos_intensity = Column(Float, nullable=False, default=0.5)
    steps = Column(Integer, nullable=False, default=100)
    initial_state = Column(JSONB, nullable=False, default=dict)
    history = Column(JSONB, nullable=False, default=list)
    metrics = Column(JSONB, nullable=False, default=dict)
    comparison = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    note = Column(Text, nullable=True)
