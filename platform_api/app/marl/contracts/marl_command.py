from __future__ import annotations

from pydantic import BaseModel, Field


class MarlCommand(BaseModel):
    command: str = Field(..., examples=["MARL.TrainingRequested"])
    correlation_id: str
    analysis_id: str | None = None
    scenario_id: str | None = None
    policy_version_id: str | None = None
    user_id: str | None = None


class MarlTrainRequest(BaseModel):
    policy_name: str = "topology_marl_v1"
    dataset_version: str = "local_snapshot_v1"
    environment: str = "local"
    parameters: dict = Field(default_factory=dict)


class MarlShadowRunRequest(BaseModel):
    analysis_id: str | None = None
    scenario_id: str | None = None
    policy_version_id: str | None = None
