from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base


class Tenant(Base):
    __tablename__ = "tenants"

    tenant_id = Column(String(100), primary_key=True, index=True)
    display_name = Column(String(255), nullable=False)
    environment = Column(String(50), nullable=False, default="local", index=True)
    status = Column(String(50), nullable=False, default="active", index=True)
    config = Column(JSONB, nullable=False, default=dict)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
