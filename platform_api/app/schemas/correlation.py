from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class CorrelationConfidenceRead(BaseModel):
    event_id: str
    score: float
    level: str
    source: str | None = None
    event_time: datetime | None = None
    message: str | None = None


class CorrelationIncidentRead(BaseModel):
    incident_id: str
    number: str
    priority: int | None = None
    state: str | None = None
    confidence: float
    confidence_level: str


class CorrelationEventRead(BaseModel):
    event_id: str
    source: str | None = None
    severity: str | None = None
    message: str | None = None
    event_time: datetime | None = None


class CorrelationGraphNodeRead(BaseModel):
    id: str
    label: str
    kind: str
    weight: float
    count: int = 1


class CorrelationGraphEdgeRead(BaseModel):
    source: str
    target: str
    relation: str


class CorrelationGraphRead(BaseModel):
    nodes: list[CorrelationGraphNodeRead]
    edges: list[CorrelationGraphEdgeRead]


class CorrelationSummaryRead(BaseModel):
    total_correlations: int
    total_incidents: int
    total_events: int
    average_confidence: float


class CorrelationRead(BaseModel):
    correlation_id: str
    entity: str | None = None
    primary_incident_id: str | None = None
    primary_incident_number: str | None = None
    confidence: float
    confidence_level: str
    incident_count: int
    event_count: int
    latest_event_time: datetime | None = None
    incidents: list[CorrelationIncidentRead]
    events: list[CorrelationEventRead]
    graph: CorrelationGraphRead
    checks: list[str]


class CorrelationListRead(BaseModel):
    summary: CorrelationSummaryRead
    items: list[CorrelationRead]


class IncidentCorrelationRead(BaseModel):
    incident_id: str
    incident_number: str
    correlation_id: str | None = None
    confidence_summary: dict[str, float | int]
    confidence: list[CorrelationConfidenceRead]
    related_incidents: list[CorrelationIncidentRead]
    related_events: list[CorrelationEventRead]
    graph: CorrelationGraphRead
    checks: list[str]
