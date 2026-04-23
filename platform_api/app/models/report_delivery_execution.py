from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class ReportDeliveryExecution(Base):
    __tablename__ = "report_delivery_executions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    outbound_job_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    provider = Column(String(100), nullable=False, index=True)
    execution_state = Column(String(50), nullable=False, index=True)
    provider_message_id = Column(String(255), nullable=True, index=True)
    duration_ms = Column(Integer, nullable=True)
    error_code = Column(String(100), nullable=True, index=True)
    error_message = Column(Text, nullable=True)
    execution_metadata = Column(JSONB, nullable=False, default=dict)
    executed_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
