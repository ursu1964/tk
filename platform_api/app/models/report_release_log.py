from __future__ import annotations

from typing import Optional

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ReportReleaseLog(Base):
    __tablename__ = "report_release_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    snapshot_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False, index=True)
    actor: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    release_state: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    channel_codes: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    group_codes: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    released_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
