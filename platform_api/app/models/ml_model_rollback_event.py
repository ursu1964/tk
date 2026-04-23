from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class MlModelRollbackEvent(Base):
    __tablename__ = "ml_model_rollbacks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    from_model_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    to_model_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    reason = Column(Text, nullable=False)
    details = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
