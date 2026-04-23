from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class AdminRecoveryAction(Base):
    __tablename__ = "admin_recovery_actions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    outbound_job_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    action_type = Column(String(100), nullable=False, index=True)
    actor = Column(String(100), nullable=True, index=True)
    note = Column(Text, nullable=True)
    details = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
