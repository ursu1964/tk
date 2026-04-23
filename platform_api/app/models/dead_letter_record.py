from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class DeadLetterRecord(Base):
    __tablename__ = "dead_letter_records"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    outbound_job_id = Column(UUID(as_uuid=True), nullable=False, unique=True, index=True)
    snapshot_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    channel_code = Column(String(100), nullable=False, index=True)
    group_code = Column(String(100), nullable=True, index=True)
    reason_code = Column(String(100), nullable=False, index=True)
    error_message = Column(Text, nullable=True)
    payload = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
