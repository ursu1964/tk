from __future__ import annotations

from pydantic import BaseModel, Field


class MLOpsModelRead(BaseModel):
    id: str
    model_name: str
    version: str
    status: str
    environment: str
    dataset_version: str | None = None
    feature_version: str | None = None
    experiment_id: str | None = None
    metrics: dict
    drift_score: float
    created_at: str
    promoted_at: str | None = None
    deprecated_at: str | None = None


class MLOpsExperimentRead(BaseModel):
    id: str
    model_name: str
    parameters: dict
    dataset_version: str
    feature_version: str
    metrics: dict
    created_at: str


class MLOpsBacktestPointRead(BaseModel):
    index: int
    pred: float
    actual: float
    window: list[float]


class MLOpsBacktestRead(BaseModel):
    model: MLOpsModelRead
    results: list[MLOpsBacktestPointRead]
    metrics: dict
    report: dict


class MLOpsPromotionApprovalRead(BaseModel):
    id: str
    model_id: str
    status: str
    reason: str


class MLOpsPromotionRead(BaseModel):
    status: str
    model: MLOpsModelRead | None = None
    approval: MLOpsPromotionApprovalRead | None = None
    approval_id: str | None = None
    model_id: str | None = None


class MLOpsRollbackRead(BaseModel):
    rollback_id: str
    from_model_id: str
    to_model_id: str
    to_model: MLOpsModelRead


class MLOpsLineageRead(BaseModel):
    id: str
    model_name: str
    version: str
    status: str
    environment: str
    dataset_version: str | None = None
    feature_version: str | None = None
    experiment_id: str | None = None
    metrics: dict
    drift_score: float
    created_at: str
    promoted_at: str | None = None
    deprecated_at: str | None = None


class MLOpsOverviewRead(BaseModel):
    models: list[MLOpsModelRead]
    experiments: list[MLOpsExperimentRead]
    approvals: list[dict] = Field(default_factory=list)
    rollbacks: list[dict] = Field(default_factory=list)
