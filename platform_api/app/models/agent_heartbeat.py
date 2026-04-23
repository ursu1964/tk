from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class AgentHeartbeat(Base):
    __tablename__ = "agent_heartbeats"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    role = Column(String(100), nullable=False, index=True)
    agent = Column(String(100), nullable=False, index=True)
    status = Column(String(50), nullable=False, default="active", index=True)
    message_type = Column(String(100), nullable=True, index=True)
    note = Column(String(255), nullable=True)
    anchors = Column(JSONB, nullable=False, default=dict)
    observed_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
