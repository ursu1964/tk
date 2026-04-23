from __future__ import annotations

from pydantic import BaseModel, Field


class DecisionPolicyRead(BaseModel):
    policy_id: str
    decision: str
    severity: str
    enforcement_mode: str
    reason: str
    rules_applied: list[dict[str, str]] = Field(default_factory=list)


class DecisionRecordRead(BaseModel):
    id: str
    incident_id: str
    tenant_id: str
    action: str
    confidence: float
    model: str
    status: str
    reason: str | None = None
    alternatives: list[str] = Field(default_factory=list)
    policy: DecisionPolicyRead | None = None
    inputs: dict = Field(default_factory=dict)
    output: dict = Field(default_factory=dict)
    trace_id: str | None = None
    correlation_id: str | None = None
    created_at: str


class DecisionAuditEventRead(BaseModel):
    id: str
    incident_id: str
    event_type: str
    payload: dict = Field(default_factory=dict)
    correlation_id: str | None = None
    trace_id: str | None = None
    created_at: str


class IncidentDecisionRead(BaseModel):
    incident_id: str
    recommended_action: str
    confidence: float
    reason: str
    model: str
    status: str
    advisory_only: bool
    approval_required: bool
    alternatives: list[str] = Field(default_factory=list)
    policy: DecisionPolicyRead | None = None
    decision: dict = Field(default_factory=dict)
    execution_context: dict = Field(default_factory=dict)
    plan: dict = Field(default_factory=dict)
    record: DecisionRecordRead | None = None
    audit_event: DecisionAuditEventRead | None = None

