from __future__ import annotations

from pydantic import BaseModel, Field


class SimulationRunRequest(BaseModel):
    scenario_code: str = "degradation"
    steps: int = 50
    chaos_intensity: float = 0.5


class SimulationRunRead(BaseModel):
    id: str
    scenario_code: str
    policy_code: str | None = None
    chaos_intensity: float
    steps: int
    initial_state: dict
    history: list[dict]
    metrics: dict
    comparison: dict
    created_at: str


class SimulationCompareRead(BaseModel):
    baseline: SimulationRunRead
    policy: SimulationRunRead | None = None
    delta: dict | None = None


class SimulationPolicyTestRead(BaseModel):
    metrics: dict
    runbook_feedback: dict
    ml_feedback: list[float]


class SimulationListRead(BaseModel):
    runs: list[SimulationRunRead] = Field(default_factory=list)
