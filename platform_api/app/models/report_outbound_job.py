from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class ReportOutboundJob(Base):
    __tablename__ = "report_outbound_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    snapshot_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    environment = Column(String(50), nullable=False, default="local", index=True)
    channel_code = Column(String(100), nullable=False, index=True)
    group_code = Column(String(100), nullable=True, index=True)
    priority = Column(Integer, nullable=False, default=0, index=True)
    partition_key = Column(String(100), nullable=False, default="general", index=True)
    state = Column(String(50), nullable=False, default="queued", index=True)
    retry_count = Column(Integer, nullable=False, default=0)
    max_retries = Column(Integer, nullable=False, default=3)
    last_error = Column(Text, nullable=True)
    next_retry_at = Column(DateTime(timezone=True), nullable=True, index=True)
    payload = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
