from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class IncidentBase(BaseModel):
    number: str
    category: str | None = None
    subcategory: str | None = None
    cmdb_ci: str | None = None
    business_service: str | None = None
    service_offering: str | None = None
    assignment_group: str | None = None
    assigned_to: str | None = None
    state: str | None = None
    incident_state: str | None = None
    active: bool = True
    reopen_count: int = 0
    impact: int | None = None
    urgency: int | None = None
    priority: int | None = None
    short_description: str | None = None
    description: str | None = None
    opened_at: datetime | None = None
    resolved_at: datetime | None = None
    closed_at: datetime | None = None
    due_date: datetime | None = None
    sla_due: datetime | None = None
    close_code: str | None = None
    close_notes: str | None = None
    correlation_id: str | None = None
    correlation_display: str | None = None
    u_alert_id: str | None = None
    u_source_system: str | None = None


class IncidentCreate(IncidentBase):
    pass


class IncidentRead(IncidentBase):
    model_config = ConfigDict(from_attributes=True)

    sys_id: uuid.UUID
    sys_created_on: datetime | None = None
    sys_created_by: str | None = None
    sys_updated_on: datetime | None = None
    sys_updated_by: str | None = None


class IncidentSlaRead(BaseModel):
    status: str
    opened_at: datetime | None = None
    sla_due: datetime | None = None
    resolved_at: datetime | None = None
    closed_at: datetime | None = None


class IncidentBreachRiskRead(BaseModel):
    score: float
    label: str


class IncidentCorrelationConfidenceRead(BaseModel):
    event_id: str
    score: float
    level: str
    source: str | None = None
    event_time: datetime | None = None
    message: str | None = None


class IncidentRelatedServerRead(BaseModel):
    id: uuid.UUID
    hostname: str
    ip_address: str | None = None
    environment: str | None = None


class IncidentRelatedApplicationRead(BaseModel):
    id: uuid.UUID
    name: str
    tier: str | None = None
    owner: str | None = None


class IncidentRelatedEventRead(BaseModel):
    id: uuid.UUID
    event_time: datetime | None = None
    source: str | None = None
    severity: str | None = None
    message: str | None = None
    correlation_id: str | None = None


class IncidentExecutionContextRead(BaseModel):
    incident_id: str
    correlation_id: str | None = None
    cmdb_ci: str | None = None
    priority: int | None = None
    environment: str | None = None
    related_servers: list[str] = Field(default_factory=list)
    related_applications: list[str] = Field(default_factory=list)
    related_events: list[str] = Field(default_factory=list)


class TicketingHistoryEntryRead(BaseModel):
    status: str | None = None
    timestamp: datetime | None = None
    note: str | None = None


class TicketingContextRead(BaseModel):
    source: str | None = None
    source_system: str | None = None
    ticket_number: str | None = None
    external_state: str | None = None
    priority: int | None = None
    assignment_group: str | None = None
    assignee: str | None = None
    sync_status: str | None = None
    summary: str | None = None
    business_effect: str | None = None
    history: list[TicketingHistoryEntryRead] = Field(default_factory=list)


class IncidentDetailRead(IncidentRead):
    sla: IncidentSlaRead | None = None
    breach_risk: IncidentBreachRiskRead | None = None
    correlation_confidence: list[IncidentCorrelationConfidenceRead] = Field(default_factory=list)
    ticketing_context: TicketingContextRead | None = None
    related_servers: list[IncidentRelatedServerRead] = Field(default_factory=list)
    related_applications: list[IncidentRelatedApplicationRead] = Field(default_factory=list)
    related_events: list[IncidentRelatedEventRead] = Field(default_factory=list)
    business_duration: int | None = None
    calendar_duration: int | None = None
    parent_incident: str | None = None
    problem_id: str | None = None
    change_request: str | None = None
    caused_by: str | None = None
    related_records: str | None = None
    work_notes: str | None = None
    comments: str | None = None
    execution_context: IncidentExecutionContextRead | None = None
