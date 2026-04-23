from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class TenantConfigPayload(BaseModel):
    systems: list[str] = Field(default_factory=list)
    thresholds: dict[str, float] = Field(default_factory=dict)
    allowed_actions: list[str] = Field(default_factory=list)
    advisory_context: dict[str, Any] = Field(default_factory=dict)


class TenantBase(BaseModel):
    tenant_id: str
    display_name: str
    environment: str = "local"
    status: str = "active"
    config: TenantConfigPayload = Field(default_factory=TenantConfigPayload)
    notes: str | None = None


class TenantCreate(TenantBase):
    pass


class TenantUpdate(BaseModel):
    display_name: str | None = None
    environment: str | None = None
    status: str | None = None
    config: TenantConfigPayload | None = None
    notes: str | None = None


class TenantRead(TenantBase):
    model_config = ConfigDict(from_attributes=True)

    created_at: datetime
    updated_at: datetime


class TenantSummaryRead(BaseModel):
    tenant_id: str
    display_name: str
    environment: str
    status: str
    incident_count: int
    active_incident_count: int
    metric_count: int
    approval_count: int
    action_event_count: int
    simulation_run_count: int
    config: TenantConfigPayload
