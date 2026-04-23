from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


ActionSource = Literal["autonomy", "marl", "simulation", "mlops", "manual"]


class ActionSpec(BaseModel):
    action: str
    type: str
    risk: str
    rollback_capable: bool = False
    source_module: ActionSource = "autonomy"
    version: str = "v1"
    label: str | None = None


class ActionDecision(BaseModel):
    action: str
    type: str
    risk: str
    source_module: ActionSource = "autonomy"
    version: str = "v1"
    policy_result: str | bool | None
    allowed: bool
    requires_approval: bool
    reason: str
    context: dict = Field(default_factory=dict)


class ExecutionEnvelope(BaseModel):
    action: str
    type: str
    source_module: ActionSource = "autonomy"
    version: str = "v1"
    policy_result: str | bool | None = None
    allowed: bool = False
    requires_approval: bool = False
    approved: bool = False
    actor: str | None = None
    reason: str | None = None
    context: dict = Field(default_factory=dict)
    policy_context: dict = Field(default_factory=dict)


MARL_TO_AUTONOMY_ACTION_MAP: dict[str, str] = {
    "RECOMMEND_SCALE_WORKERS": "SCALE_ANALYTICS_WORKERS",
    "RECOMMEND_CHANGE_FREEZE": "CHANGE_FREEZE",
    "RUN_DEEP_ANALYSIS": "DEEP_ANALYSIS",
    "RECOMMEND_RESOLUTION_ORDER": "DEEP_ANALYSIS",
    "SIMULATE_FIX_ORDER": "DEEP_ANALYSIS",
    "FOCUS_ROOT_CANDIDATE": "DEEP_ANALYSIS",
    "DO_NOTHING": "DEEP_ANALYSIS",
}
