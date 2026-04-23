from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


JOB_TYPES = (
    "incident_ingest",
    "analytics_run",
    "marl_train",
    "marl_shadow",
    "marl_recommendation",
    "forecast_run",
    "report_generate",
)


class MarlAnchors(BaseModel):
    analysis_id: UUID | None = None
    scenario_id: UUID | None = None
    workspace_id: UUID | None = None
    job_id: UUID | None = None


class MarlTimeRange(BaseModel):
    from_: datetime | None = Field(default=None, alias="from")
    to: datetime | None = None


class MarlJobInput(BaseModel):
    ticket_ids: list[str] = Field(default_factory=list)
    time_range: MarlTimeRange | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class MarlJobMetadata(BaseModel):
    requested_by: str | None = None
    priority: int = 3


class MarlJobPayload(BaseModel):
    job_id: UUID
    job_type: str
    environment: str = "dev"
    partition_key: str
    anchors: MarlAnchors = Field(default_factory=MarlAnchors)
    input: MarlJobInput = Field(default_factory=MarlJobInput)
    metadata: MarlJobMetadata = Field(default_factory=MarlJobMetadata)

