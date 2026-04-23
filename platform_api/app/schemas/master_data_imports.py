from __future__ import annotations

from pydantic import BaseModel, Field


class ServerImportRequest(BaseModel):
    file_path: str = Field(..., examples=["/home/user/tk/mock_data/servers.csv"])


class ApplicationImportRequest(BaseModel):
    file_path: str = Field(..., examples=["/home/user/tk/mock_data/applications.csv"])


class ImportSummaryResult(BaseModel):
    file_path: str
    parsed_rows: int
    imported_rows: int
    skipped_rows: int
    status: str


class ServerApplicationLinkRequest(BaseModel):
    file_path: str = Field(..., examples=["/home/user/tk/mock_data/servers.csv"])


class ServerApplicationLinkResult(BaseModel):
    file_path: str
    created_links: int
    skipped_links: int
    status: str
