from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class ReportPublishRecord(Base):
    __tablename__ = "report_publish_records"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    snapshot_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    publish_target = Column(String(100), nullable=False, index=True)
    publish_url = Column(Text, nullable=False)
    published_by = Column(String(100), nullable=True, index=True)
    published_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    note = Column(Text, nullable=True)
