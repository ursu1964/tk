from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class MarlRecommendationRead(BaseModel):
    id: str
    analysis_id: str | None = None
    scenario_id: str | None = None
    policy_version_id: str
    target_node_id: str
    proposed_action: str
    rationale: dict
    risk_level: str
    status: str
    created_at: datetime
    score: float | None = None

