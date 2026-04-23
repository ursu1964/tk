from __future__ import annotations

from pydantic import BaseModel, Field


class IncidentIngestCommand(BaseModel):
    incident_id: str
    tenant_id: str = "default"
    environment: str = "dev"
    priority: int = 3
    context: dict = Field(default_factory=dict)
    trace_context: dict = Field(default_factory=dict)
    request_id: str | None = None
    correlation_id: str | None = None


class IncidentIngestResult(BaseModel):
    job_id: str
    status: str

