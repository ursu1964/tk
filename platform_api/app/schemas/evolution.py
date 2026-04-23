from __future__ import annotations

from pydantic import BaseModel, Field


class EvolutionStrategyRead(BaseModel):
    id: str
    component: str
    strategy_code: str
    version: str
    weights: dict
    metrics: dict
    status: str
    score: float
    created_at: str


class EvolutionSuggestionRead(BaseModel):
    id: str
    component: str
    suggestion_code: str
    suggestion: str
    expected_gain: float
    risk: str
    status: str
    context: dict
    created_at: str


class EvolutionStateRead(BaseModel):
    name: str
    enabled: bool
    version: str
    updated_at: str
    note: str | None = None


class EvolutionLogRead(BaseModel):
    id: str
    component: str
    version_from: str
    version_to: str
    change: dict
    outcome: dict
    created_at: str


class EvolutionActionOutcomeRead(BaseModel):
    id: str
    action: str
    context: dict
    outcome: dict
    created_at: str


class EvolutionOverviewRead(BaseModel):
    states: list[EvolutionStateRead]
    strategies: list[EvolutionStrategyRead]
    suggestions: list[EvolutionSuggestionRead]
    logs: list[EvolutionLogRead]
    outcomes: list[EvolutionActionOutcomeRead] = Field(default_factory=list)
    guardrails: list[str] = Field(default_factory=list)


class EvolutionEvaluateRequest(BaseModel):
    scenario_code: str = "degradation"
    steps: int = 30
    chaos_intensity: float = 0.5
    exploration_rate: float = 0.1


class EvolutionKillSwitchRead(BaseModel):
    autonomy_enabled: bool
    reason: str
