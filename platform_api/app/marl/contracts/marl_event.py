from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class MarlEvent(BaseModel):
    event: str
    correlation_id: str
    analysis_id: str | None = None
    scenario_id: str | None = None
    policy_version_id: str | None = None
    user_id: str | None = None
    timestamp: datetime

