from __future__ import annotations

from pydantic import BaseModel, Field


class AutonomyMlForecastPointRead(BaseModel):
    step: int
    value: float
    lower: float
    upper: float
    confidence: float


class AutonomyMlForecastRead(BaseModel):
    signal_code: str
    horizon: int
    input_series: list[float]
    points: list[AutonomyMlForecastPointRead]
    trend: str
    confidence: float
    peak: float
    mean: float


class AutonomyMlAnomalyRead(BaseModel):
    score: float
    level: str
    signals: list[str]


class AutonomyMlPolicyRead(BaseModel):
    base_thresholds: dict
    adjusted_thresholds: dict
    recommendations: list[str]


class AutonomyMlTuningRead(BaseModel):
    action: str
    base_score: float
    tuned_score: float
    tuning_factor: float
    success_rate: float
    evidence_count: int


class AutonomyMlDashboardRead(BaseModel):
    forecast: AutonomyMlForecastRead
    anomaly: AutonomyMlAnomalyRead
    policy: AutonomyMlPolicyRead
    tuning: list[AutonomyMlTuningRead]
    summary: list[str]
    forecast_snapshot: dict
    tuning_snapshots: list[dict] = Field(default_factory=list)


class AutonomyMlHistoryRead(BaseModel):
    forecast_snapshots: list[dict]
    tuning_snapshots: list[dict]
