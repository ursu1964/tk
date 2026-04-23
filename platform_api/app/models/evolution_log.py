from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class EvolutionLog(Base):
    __tablename__ = "evolution_log"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    component = Column(String(100), nullable=False, index=True)
    version_from = Column(String(100), nullable=False, index=True)
    version_to = Column(String(100), nullable=False, index=True)
    change = Column(JSONB, nullable=False, default=dict)
    outcome = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
