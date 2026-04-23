from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, String
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class OutboundIdempotencyKey(Base):
    __tablename__ = "outbound_idempotency_keys"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    outbound_job_id = Column(UUID(as_uuid=True), nullable=False, unique=True, index=True)
    idempotency_key = Column(String(255), nullable=False, unique=True, index=True)
    consumed = Column(Boolean, nullable=False, default=False, index=True)
    consumed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
