from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class AutonomyApprovalRequest(Base):
    __tablename__ = "approval_queue"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(String(100), nullable=False, default="default", index=True)
    action = Column(String(100), nullable=False, index=True)
    risk = Column(String(50), nullable=False, index=True)
    context = Column(JSONB, nullable=False, default=dict)
    status = Column(String(50), nullable=False, default="pending", index=True)
    reason = Column(Text, nullable=False)
    decided_by = Column(String(100), nullable=True, index=True)
    decision_note = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    decided_at = Column(DateTime(timezone=True), nullable=True, index=True)
