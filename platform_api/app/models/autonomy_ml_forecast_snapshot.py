from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class AutonomyMlForecastSnapshot(Base):
    __tablename__ = "autonomy_ml_forecast_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    signal_code = Column(String(100), nullable=False, index=True)
    horizon = Column(Integer, nullable=False, default=6)
    input_series = Column(JSONB, nullable=False, default=list)
    forecast = Column(JSONB, nullable=False, default=dict)
    anomaly_score = Column(Float, nullable=False, default=0.0, index=True)
    confidence = Column(Float, nullable=False, default=0.0, index=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
