from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel

from app.schemas.analytics import (
    HotspotServerItem,
    IncidentPressureItem,
    IncidentTrendItem,
    SlaBreachItem,
)


class AnalyticsSummaryReport(BaseModel):
    report_name: str
    generated_at: datetime
    total_open_incidents: int
    total_sla_breaches: int
    total_pressure: int
    top_hotspot_server: str | None
    pressure_breakdown: list[IncidentPressureItem]
    hotspot_servers: list[HotspotServerItem]
    incidents_over_time: list[IncidentTrendItem]
    sla_breaches: list[SlaBreachItem]


class ReportSnapshotCreateResponse(BaseModel):
    id: uuid.UUID
    report_name: str
    report_type: str
    generated_at: datetime
    generated_by: str
    summary_text: str | None = None


class ReportSnapshotListItem(BaseModel):
    id: uuid.UUID
    report_name: str
    report_type: str
    generated_at: datetime
    generated_by: str
    summary_text: str | None = None


class ReportSnapshotRead(BaseModel):
    id: uuid.UUID
    report_name: str
    report_type: str
    generated_at: datetime
    generated_by: str
    summary_text: str | None = None
    payload: dict
