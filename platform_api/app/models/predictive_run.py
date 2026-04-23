from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class PredictiveRun(Base):
    __tablename__ = "predictive_runs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(String(100), nullable=False, default="default", index=True)
    incident_id = Column(String(100), nullable=False, index=True)
    scenario_code = Column(String(100), nullable=False, index=True)
    steps = Column(Integer, nullable=False, default=0)
    chaos_intensity = Column(Float, nullable=False, default=0.0)
    status = Column(String(50), nullable=False, default="queued", index=True)
    error_message = Column(String(1000), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True, index=True)
    finished_at = Column(DateTime(timezone=True), nullable=True, index=True)
    execution_context = Column(JSONB, nullable=False, default=dict)
    baseline_forecast = Column(JSONB, nullable=False, default=dict)
    forecast = Column(JSONB, nullable=False, default=dict)
    model_breakdown = Column(JSONB, nullable=False, default=dict)
    anomaly_summary = Column(JSONB, nullable=False, default=dict)
    hybrid_reasoning = Column(JSONB, nullable=False, default=dict)
    comparison = Column(JSONB, nullable=False, default=dict)
    ranked_scenarios = Column(JSONB, nullable=False, default=list)
    simulation = Column(JSONB, nullable=False, default=dict)
    advisory = Column(JSONB, nullable=False, default=dict)
    shadow_ai_plan = Column(JSONB, nullable=False, default=dict)
    predictive_insight = Column(JSONB, nullable=False, default=dict)
    topology_intelligence = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
