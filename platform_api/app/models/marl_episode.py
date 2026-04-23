from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class MarlEpisode(Base):
    __tablename__ = "marl_episodes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    marl_run_id = Column(UUID(as_uuid=True), ForeignKey("marl_training_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    scenario_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    reward = Column(Float, nullable=False)
    steps = Column(Integer, nullable=False)
    metrics = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)

