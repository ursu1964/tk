from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class ControlExecuteRequest(BaseModel):
    incident_id: str
    action: str | None = None
    tenant_id: str | None = None
    actor: str | None = None
    note: str | None = None
    context: dict = Field(default_factory=dict)


class ControlActionRead(BaseModel):
    id: str
    tenant_id: str
    incident_id: str
    action: str
    mode: str
    canary_passed: bool
    rollback_triggered: bool
    status: str
    reward: float
    decision: dict = Field(default_factory=dict)
    verification: dict = Field(default_factory=dict)
    result: dict = Field(default_factory=dict)
    created_at: datetime


class ControlStatusRead(BaseModel):
    incident_id: str
    latest: ControlActionRead | None = None
    history: list[ControlActionRead] = Field(default_factory=list)
