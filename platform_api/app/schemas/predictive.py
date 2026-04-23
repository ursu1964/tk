from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.simulation import SimulationRunRead


class PredictiveScenarioCandidateRead(BaseModel):
    scenario_code: str
    title: str
    recommended_action: str
    expected_impact: str
    risk: str
    confidence: float
    score: float


class PredictiveForecastPointRead(BaseModel):
    step: int
    value: float
    lower: float
    upper: float
    confidence: float


class PredictiveForecastRead(BaseModel):
    trend: str
    peak: float
    mean: float
    confidence: float
    points: list[PredictiveForecastPointRead] = Field(default_factory=list)


class PredictiveAdvisoryRead(BaseModel):
    root_incident: str
    recommended_action: str
    expected_impact: str
    risk: str
    priority_order: list[str] = Field(default_factory=list)


class PredictiveInsightRead(BaseModel):
    scenario_code: str
    risk_score: float
    chaos_score: float
    predicted_load: float
    entropy_current: float
    entropy_forecast: float
    classification: str
    proactive_action: str
    advisory_only: bool
    signals: list[str] = Field(default_factory=list)
    details: dict = Field(default_factory=dict)


class PredictiveModelFamilyRead(BaseModel):
    family: str
    version: str
    summary: str
    confidence: float
    score: float
    state: str | None = None
    output: dict = Field(default_factory=dict)


class PredictiveModelBreakdownRead(BaseModel):
    feature_vector: dict = Field(default_factory=dict)
    markov: PredictiveModelFamilyRead
    monte_carlo: PredictiveModelFamilyRead
    lstm: PredictiveModelFamilyRead
    chaos: PredictiveModelFamilyRead
    evaluation: dict = Field(default_factory=dict)
    coverage: list[str] = Field(default_factory=list)


class PredictiveRunRequest(BaseModel):
    incident_id: uuid.UUID
    scenario_code: str = "cascade_failure"
    steps: int = 6
    chaos_intensity: float = 0.5
    scenario_description: str | None = None


class PredictiveRunRead(BaseModel):
    id: str
    tenant_id: str
    incident_id: str
    scenario_code: str
    steps: int
    chaos_intensity: float
    scenario_description: str | None = None
    status: str
    error_message: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    execution_context: dict
    baseline_forecast: PredictiveForecastRead
    forecast: PredictiveForecastRead
    model_breakdown: PredictiveModelBreakdownRead
    anomaly_summary: dict
    hybrid_reasoning: dict
    ranked_scenarios: list[PredictiveScenarioCandidateRead] = Field(default_factory=list)
    simulation: SimulationRunRead
    advisory: PredictiveAdvisoryRead
    shadow_ai_plan: dict
    predictive_insight: PredictiveInsightRead
    topology_intelligence: dict
    comparison: dict
    created_at: datetime


class PredictiveRunJobRead(BaseModel):
    job_id: str
    predictive_run_id: str
    status: str
    incident_id: str
    scenario_code: str
    steps: int
    chaos_intensity: float
    scenario_description: str | None = None
    retry_count: int = 0
    error_message: str | None = None
    created_at: datetime | None = None
    queued_at: datetime | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
