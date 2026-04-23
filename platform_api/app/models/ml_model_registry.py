from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, String
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.core.database import Base


class MlModelRegistry(Base):
    __tablename__ = "model_registry"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    model_name = Column(String(100), nullable=False, index=True)
    version = Column(String(100), nullable=False, unique=True, index=True)
    status = Column(String(50), nullable=False, default="training", index=True)
    environment = Column(String(50), nullable=False, default="local", index=True)
    dataset_version = Column(String(100), nullable=True, index=True)
    feature_version = Column(String(100), nullable=True, index=True)
    experiment_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    metrics = Column(JSONB, nullable=False, default=dict)
    drift_score = Column(Float, nullable=False, default=0.0, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    promoted_at = Column(DateTime(timezone=True), nullable=True, index=True)
    deprecated_at = Column(DateTime(timezone=True), nullable=True, index=True)
