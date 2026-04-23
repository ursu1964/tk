from __future__ import annotations

from pydantic import BaseModel, Field


class AutonomyContextRead(BaseModel):
    environment: str
    zone: str
    pressure: int
    chaos_score: float
    instability: float
    total_open_incidents: int
    total_sla_breaches: int
    worker_enabled: bool
    provider_ok: bool
    ready: bool
    signals: list[str]
    summary: str
    runbook_hint: str
    retrieved_memories: list[dict] = Field(default_factory=list)


class AutonomyDecisionRequest(BaseModel):
    context: dict = Field(default_factory=dict)


class AutonomyDecisionRead(BaseModel):
    action: str
    label: str
    type: str
    risk: str
    rollback_capable: bool = False
    status: str
    rank: int | None = None
    score: float | None = None
    policy_result: str | bool | None = None
    reason: str


class AutonomyApprovalRead(BaseModel):
    id: str
    action: str
    risk: str
    status: str
    reason: str
    decided_by: str | None = None
    decision_note: str | None = None
    created_at: str
    decided_at: str | None = None
    context: dict = Field(default_factory=dict)


class AutonomyEventRead(BaseModel):
    id: str
    action: str
    risk: str
    result_state: str
    policy_result: str | None = None
    actor: str | None = None
    created_at: str
    note: str | None = None
    details: dict = Field(default_factory=dict)


class AutonomyDashboardRead(BaseModel):
    context: AutonomyContextRead
    decisions: list[AutonomyDecisionRead]
    pending_approvals: list[AutonomyApprovalRead]
    summary: list[str]
    executed: list[AutonomyEventRead] = Field(default_factory=list)
    blocked: list[AutonomyEventRead] = Field(default_factory=list)


class AutonomyHistoryRead(BaseModel):
    approvals: list[AutonomyApprovalRead]
    events: list[AutonomyEventRead]


class AutonomyShadowDecisionRead(BaseModel):
    id: str
    tenant_id: str
    incident_id: str
    action: str
    decision_kind: str
    mode: str
    status: str
    rank: int
    score: float
    confidence: float
    policy_result: str | None = None
    approval_required: bool
    advisory_only: bool
    reason: str
    context: dict = Field(default_factory=dict)
    decision: dict = Field(default_factory=dict)
    created_at: str


class AutonomyShadowStatusRead(BaseModel):
    shadow_mode: bool
    window_days: int
    decision_count: int
    approved_count: int
    requires_approval_count: int
    blocked_count: int
    average_confidence: float
    approval_rate: float
    block_rate: float
    advisory_rate: float
    release_gate_ready: bool
    gate_status: str
    gate_reason: str
    thresholds: dict = Field(default_factory=dict)
    recent_decisions: list[AutonomyShadowDecisionRead] = Field(default_factory=list)
