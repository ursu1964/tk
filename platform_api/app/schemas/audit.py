from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AuditLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    action: str
    entity_type: str
    status: str
    source: str | None = None
    details: str | None = None
    parsed_rows: int
    imported_rows: int
    skipped_rows: int
    created_at: datetime
