from __future__ import annotations

from pydantic import BaseModel, Field


class EventImportRequest(BaseModel):
    file_path: str = Field(..., examples=["/home/user/tk/mock_data/events.csv"])


class EventImportResult(BaseModel):
    file_path: str
    parsed_rows: int
    imported_rows: int
    skipped_rows: int
    status: str
