from __future__ import annotations

from pydantic import BaseModel


class MarlShadowComparisonRead(BaseModel):
    recommendation_id: str
    baseline_action: str
    marl_action: str
    actual_outcome: dict
    comparison: dict

