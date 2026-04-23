from __future__ import annotations

from pydantic import BaseModel, Field


class GnnNodeInput(BaseModel):
    node_id: str
    kind: str
    features: dict[str, float] = Field(default_factory=dict)


class GnnEdgeInput(BaseModel):
    source: str
    target: str
    weight: float = 1.0


class GnnPredictRequest(BaseModel):
    anchor_incident_id: str | None = None
    nodes: list[GnnNodeInput]
    edges: list[GnnEdgeInput]
    scenario: str | None = None


class GnnTrainingSample(BaseModel):
    nodes: list[GnnNodeInput]
    edges: list[GnnEdgeInput]
    root_node: str


class GnnTrainRequest(BaseModel):
    samples: list[GnnTrainingSample]
    epochs: int = 25


class GnnPredictionRead(BaseModel):
    root_node: str
    influence_score: float
    propagation_path: list[str]
    node_scores: dict[str, float]
    summary: str


class GnnFusionPredictionRead(BaseModel):
    action_id: int
    action: str
    root_node: str | None
    influence_score: float
    advisory_only: bool
    reason: str


class GnnTrainRead(BaseModel):
    status: str
    epochs: int
    sample_count: int
    loss: float
    model_snapshot: dict[str, object]
