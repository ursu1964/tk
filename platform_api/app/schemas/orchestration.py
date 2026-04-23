from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class AlertImportRequest(BaseModel):
    request_id: str | None = None
    source_system: str
    correlation_id: str
    severity: str
    hostname: str
    service: str
    message: str
    event_time: datetime | None = None
    risk_level: str = "low"


class VoiceCommandRequest(BaseModel):
    request_id: str
    text: str


class CommandInterpretRequest(BaseModel):
    text: str


class CommandInterpretRead(BaseModel):
    intent: str
    target: str | None = None
    scope: str | None = None
    risk_level: str = "low"
    requires_approval: bool = False
    raw_text: str


class WorkflowStartRead(BaseModel):
    workflow_id: str
    status: str
    task_queue: str
    payload: dict = Field(default_factory=dict)


class ApprovalSignalRequest(BaseModel):
    approved: bool
    actor: str | None = None
    note: str | None = None


class ApprovalListItem(BaseModel):
    id: str
    action: str
    risk: str
    status: str
    reason: str
    decided_by: str | None = None
    decision_note: str | None = None
    created_at: str
    decided_at: str | None = None
    context: dict = Field(default_factory=dict)
