from __future__ import annotations

from pydantic import BaseModel, Field


class RLTrainRequest(BaseModel):
    tenant_id: str | None = None
    limit: int = 200
    epochs: int = 5


class RLDatasetSampleRead(BaseModel):
    state: dict = Field(default_factory=dict)
    action: str
    action_id: int
    reward: float
    context: dict = Field(default_factory=dict)
    outcome: dict = Field(default_factory=dict)
    observability: list[dict] = Field(default_factory=list)
    observed_at: str


class RLTrainRead(BaseModel):
    status: str
    dataset_size: int
    dataset_version: str | None = None
    feature_version: str | None = None
    model: dict = Field(default_factory=dict)
    history: list[dict] = Field(default_factory=list)
    samples: list[RLDatasetSampleRead] = Field(default_factory=list)
