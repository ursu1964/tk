from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.autonomy import AutonomyDashboardRead


class AnalysisRunRequest(BaseModel):
    analysis_id: str | None = None
    incident_id: str | None = None
    scenario_id: str | None = None
    workspace_id: str | None = None
    workflow_id: str | None = None
    zone: str = "STABLE"
    pressure: int | None = None
    chaos_score: float | None = None
    instability: float | None = None
    signals: list[str] = Field(default_factory=list)
    summary: str | None = None
    text: str | None = None
    trace_context: dict = Field(default_factory=dict)


class AnalysisRunRead(BaseModel):
    analysis_id: str
    dashboard: AutonomyDashboardRead
    selected_action: str | None = None
    trace: dict = Field(default_factory=dict)


class AgentExecutionRequest(BaseModel):
    action: str
    analysis_id: str | None = None
    advisory_id: str | None = None
    action_id: str | None = None
    incident_id: str | None = None
    approved: bool = False
    actor: str | None = None
    note: str | None = None
    context: dict = Field(default_factory=dict)
    trace_context: dict = Field(default_factory=dict)
    notify_slack: bool = True


class AgentExecutionRead(BaseModel):
    action_id: str
    execution_id: str
    analysis_id: str | None = None
    advisory_id: str | None = None
    incident_id: str | None = None
    action: str
    status: str
    verification: dict = Field(default_factory=dict)
    result: dict = Field(default_factory=dict)
    slack_dispatch: dict = Field(default_factory=dict)
    trace: dict = Field(default_factory=dict)


class AgentRollbackRequest(BaseModel):
    action_id: str
    execution_id: str
    action: str | None = None
    analysis_id: str | None = None
    advisory_id: str | None = None
    incident_id: str | None = None
    actor: str | None = None
    reason: str | None = None
    context: dict = Field(default_factory=dict)
    trace_context: dict = Field(default_factory=dict)
    notify_slack: bool = True


class AgentRollbackRead(BaseModel):
    action_id: str
    execution_id: str
    analysis_id: str | None = None
    advisory_id: str | None = None
    incident_id: str | None = None
    status: str
    verification: dict = Field(default_factory=dict)
    trace: dict = Field(default_factory=dict)
    slack_dispatch: dict = Field(default_factory=dict)


class AlertFlowRequest(AnalysisRunRequest):
    action: str | None = None
    approved: bool = False
    actor: str | None = None
    note: str | None = None


class AlertFlowRead(BaseModel):
    analysis: AnalysisRunRead
    execution: AgentExecutionRead | None = None
