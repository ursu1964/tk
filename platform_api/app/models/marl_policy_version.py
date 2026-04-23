from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class MarlPolicyVersion(Base):
    __tablename__ = "marl_policy_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    policy_name = Column(String(100), nullable=False, index=True)
    version = Column(String(100), nullable=False, unique=True, index=True)
    status = Column(String(50), nullable=False, default="candidate", index=True)
    artifact_path = Column(Text, nullable=False, default="")
    metrics = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    approved_by = Column(String(100), nullable=True, index=True)
    approved_at = Column(DateTime(timezone=True), nullable=True, index=True)

