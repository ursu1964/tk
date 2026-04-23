from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.gnn import GnnEdgeInput, GnnNodeInput


class CognitiveRunRequest(BaseModel):
    incident_id: str
    incident_detail: dict = Field(default_factory=dict)
    context: dict = Field(default_factory=dict)
    nodes: list[GnnNodeInput] = Field(default_factory=list)
    edges: list[GnnEdgeInput] = Field(default_factory=list)
    scenario_code: str = "cascade_failure"
    steps: int = 6
    chaos_intensity: float = 0.5
    series: list[float] = Field(default_factory=list)


class CognitiveMemoryRead(BaseModel):
    context_type: str
    data: dict


class CognitiveRunRead(BaseModel):
    run_id: str
    incident_id: str
    status: str
    graph: dict
    gnn: dict
    hybrid_reasoning: dict
    plan: dict
    memory: CognitiveMemoryRead
    retraining: dict
