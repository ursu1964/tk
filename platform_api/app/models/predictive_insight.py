from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class PredictiveInsight(Base):
    __tablename__ = "predictive_insights"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[str] = mapped_column(Text, nullable=False, default="default", index=True)
    incident_id: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    scenario_code: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    risk_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    chaos_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    predicted_load: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    entropy_current: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    entropy_forecast: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    classification: Mapped[str] = mapped_column(String(50), nullable=False, default="low")
    proactive_action: Mapped[str] = mapped_column(String(100), nullable=False, default="monitor")
    advisory_only: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    signals: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    details: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )

