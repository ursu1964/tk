from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RelatedApplicationItem(BaseModel):
    id: uuid.UUID
    name: str
    tier: str | None = None
    owner: str | None = None


class RelatedIncidentItem(BaseModel):
    sys_id: uuid.UUID
    number: str
    priority: int | None = None
    state: str | None = None
    short_description: str | None = None
    opened_at: datetime | None = None


class PressureRead(BaseModel):
    pressure_count: int
    pressure_score: int
    p1_count: int
    p2_count: int


class ServerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    hostname: str
    ip_address: str | None = None
    environment: str | None = None
    created_at: datetime | None = None


class ServerDetailRead(ServerRead):
    incident_count: int = 0
    application_count: int = 0
    pressure: PressureRead | None = None
    related_applications: list[RelatedApplicationItem] = Field(default_factory=list)
    related_incidents: list[RelatedIncidentItem] = Field(default_factory=list)
