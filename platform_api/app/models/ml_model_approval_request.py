from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class MlModelApprovalRequest(Base):
    __tablename__ = "ml_model_approval_requests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    model_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    model_name = Column(String(100), nullable=False, index=True)
    version = Column(String(100), nullable=False, index=True)
    environment = Column(String(50), nullable=False, index=True)
    status = Column(String(50), nullable=False, default="pending", index=True)
    reason = Column(Text, nullable=False)
    context = Column(JSONB, nullable=False, default=dict)
    decided_by = Column(String(100), nullable=True)
    decision_note = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    decided_at = Column(DateTime(timezone=True), nullable=True, index=True)
