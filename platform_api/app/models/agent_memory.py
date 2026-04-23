from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, String
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class AgentMemory(Base):
    __tablename__ = "agent_memory"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    context_type = Column(String(100), nullable=False, index=True)
    incident_id = Column(String(100), nullable=True, index=True)
    topic_key = Column(String(255), nullable=True, index=True)
    action = Column(String(200), nullable=True, index=True)
    result_status = Column(String(100), nullable=True, index=True)
    success = Column(Boolean, nullable=True, index=True)
    summary = Column(String(500), nullable=True)
    data = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
