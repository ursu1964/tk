from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class PriorityCountItem(BaseModel):
    priority: int | None
    incident_count: int


class ServerIncidentCountItem(BaseModel):
    server_id: str
    hostname: str
    incident_count: int


class EventCorrelationCountItem(BaseModel):
    correlation_id: str | None
    linked_incident_count: int
    linked_event_count: int


class SlaBreachItem(BaseModel):
    incident_id: str
    number: str
    state: str | None
    priority: int | None
    opened_at: datetime | None
    sla_due: datetime | None
    minutes_past_sla: int


class IncidentPressureItem(BaseModel):
    priority: int | None
    active_incident_count: int
    weight: int
    weighted_pressure: int


class IncidentPressureSummary(BaseModel):
    total_pressure: int
    breakdown: list[IncidentPressureItem]


class HotspotServerItem(BaseModel):
    server_id: str
    hostname: str
    incident_count: int
    weighted_score: int


class IncidentTrendItem(BaseModel):
    bucket_start: datetime
    incident_count: int


class AnalyticsSummary(BaseModel):
    total_open_incidents: int
    total_sla_breaches: int
    total_pressure: int
    top_hotspot_server: str | None
    incidents_last_7_buckets: list[IncidentTrendItem]
    pressure_breakdown: list[IncidentPressureItem]
    hotspot_servers: list[HotspotServerItem]
