from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, String
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class EvolutionStrategySnapshot(Base):
    __tablename__ = "evolution_strategy_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    component = Column(String(100), nullable=False, index=True)
    strategy_code = Column(String(100), nullable=False, index=True)
    version = Column(String(100), nullable=False, index=True)
    weights = Column(JSONB, nullable=False, default=dict)
    metrics = Column(JSONB, nullable=False, default=dict)
    status = Column(String(50), nullable=False, default="candidate", index=True)
    score = Column(Float, nullable=False, default=0.0, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
