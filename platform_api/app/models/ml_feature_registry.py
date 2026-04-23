from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text

from app.core.database import Base


class MlFeatureRegistry(Base):
    __tablename__ = "feature_registry"

    name = Column(String(100), primary_key=True)
    version = Column(String(100), primary_key=True)
    definition = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
