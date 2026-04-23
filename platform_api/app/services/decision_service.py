from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any
from uuid import NAMESPACE_URL, UUID, uuid4, uuid5

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.compliance import build_audit_record, persist_audit_record
from app.ai.decision import decide
from app.events.catalog import validate_event_type
from app.runtime.events.emitter import emit_runtime_event
from app.services.incident_detail_service import IncidentDetailService

if TYPE_CHECKING:
    from app.models.decision_audit_event import DecisionAuditEvent
    from app.models.decision_record import DecisionRecord


@dataclass
class _DecisionAgent:
    action: str
    threshold: float

    def propose(self, context: dict[str, Any]) -> dict[str, str]:
        return {"action": self.action}

    def confidence(self, context: dict[str, Any]) -> float:
        chaos = float(context.get("chaos_score", 0.0) or 0.0)
        pressure = float(context.get("pressure", 0.0) or 0.0)
        priority = int(context.get("priority", 3) or 3)
        if self.action == "restart_service":
            return min(0.95, self.threshold + (chaos * 0.15) + (0.05 if priority <= 2 else 0.0))
        if self.action == "scale_resource":
            return min(0.95, self.threshold + (pressure / 100.0) * 0.2)
        if self.action == "reroute_traffic":
            return min(0.95, self.threshold + (chaos * 0.2))
        if self.action == "escalate":
            return min(0.98, self.threshold + (0.15 if priority <= 1 else 0.0))
        if self.action == "group_with_cluster":
            return min(0.90, self.threshold + (0.1 if len(context.get("related_servers", [])) > 1 else 0.0))
        return self.threshold


class _DecisionModel:
    def forward(self, state: dict[str, Any]) -> list[float]:
        priority = float(state.get("priority", 3) or 3)
        chaos = float(state.get("chaos_score", 0.0) or 0.0)
        pressure = float(state.get("pressure", 0.0) or 0.0)
        breach = float(state.get("breach_risk", 0.0) or 0.0)
        urgency = float(state.get("urgency", 0.0) or 0.0)
        return [
            round(0.32 + chaos * 0.18 + breach * 0.06, 4),
            round(0.28 + (pressure / 100.0) * 0.30 + (1.0 - breach) * 0.05, 4),
            round(0.30 + chaos * 0.24 + breach * 0.14, 4),
            round(0.56 if priority <= 1 else 0.28 + urgency * 0.20, 4),
            round(0.18 + (1.0 - chaos) * 0.14, 4),
            round(0.20 + breach * 0.10, 4),
        ]


def _build_swarm_agents(context: dict[str, Any]) -> list[_DecisionAgent]:
    breach = float(context.get("breach_risk", 0.0) or 0.0)
    chaos = float(context.get("chaos_score", 0.0) or 0.0)
    pressure = float(context.get("pressure", 0.0) or 0.0)
    return [
        _DecisionAgent(action="restart_service", threshold=0.45 + (0.1 if breach >= 0.6 else 0.0)),
        _DecisionAgent(action="scale_resource", threshold=0.50 + (0.1 if pressure >= 70 else 0.0)),
        _DecisionAgent(action="reroute_traffic", threshold=0.48 + (0.12 if chaos >= 0.75 else 0.0)),
        _DecisionAgent(action="escalate", threshold=0.58),
        _DecisionAgent(action="group_with_cluster", threshold=0.40),
    ]


def _build_incident_context(detail: dict[str, Any], tenant_id: str | None, context_override: dict[str, Any] | None = None) -> dict[str, Any]:
    execution_context = dict(detail.get("execution_context") or {})
    correlation_scores = list(detail.get("correlation_confidence") or [])
    breach_risk = dict(detail.get("breach_risk") or {})
    related_servers = list(execution_context.get("related_servers") or [])
    related_applications = list(execution_context.get("related_applications") or [])
    related_events = list(execution_context.get("related_events") or [])
    priority = int(detail.get("priority") or execution_context.get("priority") or 3)
    environment = str(execution_context.get("environment") or "unknown")
    chaos_score = max(
        float(breach_risk.get("score", 0.0) or 0.0),
        min(0.95, (sum(float(item.get("score", 0.0) or 0.0) for item in correlation_scores) / max(len(correlation_scores), 1)) * 0.75),
    )
    pressure = max(0, (priority * 20) + (len(related_servers) * 8) + (len(related_events) * 4))
    context = {
        **execution_context,
        **(context_override or {}),
        "incident_id": str(detail.get("sys_id") or execution_context.get("incident_id") or ""),
        "tenant_id": tenant_id or str(detail.get("tenant_id") or execution_context.get("tenant_id") or "default"),
        "environment": environment,
        "priority": priority,
        "chaos_score": round(chaos_score, 4),
        "pressure": pressure,
        "risk": str(breach_risk.get("label") or "low"),
        "breach_risk": round(float(breach_risk.get("score", 0.0) or 0.0), 4),
        "criticality": 1.0 if priority <= 1 else 0.6 if priority == 2 else 0.35,
        "blast_radius": round(min(1.0, len(related_servers) / 5.0), 4),
        "urgency": 1.0 if priority <= 1 else 0.7 if priority == 2 else 0.4,
        "correlation_id": detail.get("correlation_id"),
        "trace_id": detail.get("correlation_id"),
        "summary": f"Incident {detail.get('number')} in {environment} with breach risk {breach_risk.get('label', 'unknown')}.",
        "related_servers": related_servers,
        "related_applications": related_applications,
        "related_events": related_events,
    }
    return context


def _build_plan(detail: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    breach = float(detail.get("breach_risk", {}).get("score", 0.0) or 0.0)
    priority = int(context.get("priority", 3) or 3)
    environment = str(context.get("environment") or "unknown")
    if environment == "prod" and priority <= 1:
        return {
            "preferred_action": "escalate",
            "confidence": 0.94,
            "advisory_only": True,
            "approval_required": True,
            "reason": "Production P1 incidents require operator approval.",
        }
    if breach >= 0.80:
        return {
            "preferred_action": "reroute_traffic",
            "confidence": 0.88,
            "advisory_only": True,
            "approval_required": True,
            "reason": "High breach risk suggests blast-radius reduction before direct remediation.",
        }
    if breach >= 0.60:
        return {
            "preferred_action": "scale_resource",
            "confidence": 0.80,
            "advisory_only": True,
            "approval_required": False,
            "reason": "Moderate breach risk favors capacity relief.",
        }
    if priority == 2:
        return {
            "preferred_action": "restart_service",
            "confidence": 0.72,
            "advisory_only": False,
            "approval_required": False,
            "reason": "P2 incidents can usually be remediated with service restart.",
        }
    return {
        "preferred_action": "ignore",
        "confidence": 0.55,
        "advisory_only": False,
        "approval_required": False,
        "reason": "No high-confidence remediation was identified.",
    }


def _serialize_record(record: DecisionRecord | None) -> dict[str, Any] | None:
    if record is None:
        return None
    return {
        "id": str(record.id),
        "incident_id": str(record.incident_id),
        "tenant_id": record.tenant_id,
        "action": record.action,
        "confidence": float(record.confidence),
        "model": record.model,
        "status": record.status,
        "reason": record.reason,
        "alternatives": list(record.alternatives or []),
        "policy": dict(record.policy or {}),
        "inputs": dict(record.inputs or {}),
        "output": dict(record.output or {}),
        "trace_id": record.trace_id,
        "correlation_id": record.correlation_id,
        "created_at": record.created_at.isoformat(),
    }


def _serialize_audit_event(event: DecisionAuditEvent | None) -> dict[str, Any] | None:
    if event is None:
        return None
    return {
        "id": str(event.id),
        "incident_id": str(event.incident_id),
        "event_type": event.event_type,
        "payload": dict(event.payload or {}),
        "correlation_id": event.correlation_id,
        "trace_id": event.trace_id,
        "created_at": event.created_at.isoformat(),
    }


def _coerce_uuid(value: Any) -> UUID:
    try:
        return UUID(str(value))
    except Exception:
        return uuid5(NAMESPACE_URL, str(value))


def _build_response(
    *,
    detail: dict[str, Any],
    context: dict[str, Any],
    plan: dict[str, Any],
    decision: dict[str, Any],
    record: DecisionRecord | None = None,
    audit_event: DecisionAuditEvent | None = None,
) -> dict[str, Any]:
    policy = decision.get("policy", {})
    return {
        "incident_id": str(detail.get("sys_id") or context.get("incident_id") or ""),
        "recommended_action": decision.get("action", plan.get("preferred_action", "ignore")),
        "confidence": float(decision.get("confidence", plan.get("confidence", 0.0)) or 0.0),
        "reason": str(decision.get("reason") or plan.get("reason") or ""),
        "model": "rl+swarm+policy",
        "status": str(policy.get("decision") or ("approved" if not decision.get("approval_required") else "requires_approval")),
        "advisory_only": bool(decision.get("advisory_only", plan.get("advisory_only", True))),
        "approval_required": bool(decision.get("approval_required", plan.get("approval_required", False))),
        "alternatives": list(decision.get("alternatives") or []),
        "policy": {
            "policy_id": policy.get("policy_id", "default_allow"),
            "decision": policy.get("decision", "allow"),
            "severity": policy.get("severity", "low"),
            "enforcement_mode": policy.get("enforcement_mode", "advisory"),
            "reason": policy.get("reason", ""),
            "rules_applied": list(policy.get("rules_applied") or []),
        },
        "decision": decision,
        "execution_context": context,
        "plan": plan,
        "record": _serialize_record(record),
        "audit_event": _serialize_audit_event(audit_event),
    }


def _persist_decision_artifacts(
    db: Session | None,
    detail: dict[str, Any],
    context: dict[str, Any],
    plan: dict[str, Any],
    decision: dict[str, Any],
    *,
    emit_event: bool = False,
) -> dict[str, Any]:
    from app.models.decision_audit_event import DecisionAuditEvent
    from app.models.decision_record import DecisionRecord

    record: DecisionRecord | None = None
    audit_event: DecisionAuditEvent | None = None
    if db is None:
        return _build_response(detail=detail, context=context, plan=plan, decision=decision)

    audit_record = build_audit_record(
        incident_id=str(detail.get("sys_id") or context.get("incident_id") or ""),
        action=str(decision.get("action", plan.get("preferred_action", "ignore"))),
        alternatives=list(decision.get("alternatives") or []),
        confidence=float(decision.get("confidence", plan.get("confidence", 0.0)) or 0.0),
        context=context,
        policy=decision.get("policy", {}),
        chosen_action=str(decision.get("action", plan.get("preferred_action", "ignore"))),
        trace_id=str(context.get("trace_id") or ""),
        correlation_id=str(context.get("correlation_id") or ""),
    )
    persist_audit_record(db, audit_record=audit_record)
    record = DecisionRecord(
        id=uuid4(),
        incident_id=_coerce_uuid(detail.get("sys_id") or context.get("incident_id")),
        tenant_id=str(context.get("tenant_id") or "default"),
        action=str(decision.get("action", plan.get("preferred_action", "ignore"))),
        confidence=float(decision.get("confidence", plan.get("confidence", 0.0)) or 0.0),
        model="rl+swarm+policy",
        status=str(decision.get("policy", {}).get("decision") or "allow"),
        reason=str(decision.get("reason") or plan.get("reason") or ""),
        alternatives=list(decision.get("alternatives") or []),
        policy=dict(decision.get("policy") or {}),
        inputs={"context": context, "plan": plan},
        output=decision,
        trace_id=str(context.get("trace_id") or ""),
        correlation_id=str(context.get("correlation_id") or ""),
    )
    audit_event = DecisionAuditEvent(
        id=uuid4(),
        incident_id=_coerce_uuid(detail.get("sys_id") or context.get("incident_id")),
        event_type="DecisionReady",
        payload={"decision": decision, "plan": plan, "context": context},
        correlation_id=str(context.get("correlation_id") or ""),
        trace_id=str(context.get("trace_id") or ""),
    )
    db.add(record)
    db.add(audit_event)
    db.commit()
    db.refresh(record)
    db.refresh(audit_event)

    if emit_event:
        try:
            validate_event_type("DecisionReady")
            emit_runtime_event(
                db,
                event_type="DecisionReady",
                environment=str(context.get("environment") or "dev"),
                anchors={
                    "incident_id": str(detail.get("sys_id") or context.get("incident_id") or ""),
                    "correlation_id": str(context.get("correlation_id") or ""),
                },
                status="success",
                metadata={
                    "model": "rl+swarm+policy",
                    "status": record.status,
                    "action": record.action,
                },
                data={
                    "decision": decision,
                    "plan": plan,
                    "record_id": str(record.id),
                },
                trace_context={
                    "trace_id": str(context.get("trace_id") or ""),
                    "correlation_id": str(context.get("correlation_id") or ""),
                },
            )
        except Exception:
            pass

    return _build_response(detail=detail, context=context, plan=plan, decision=decision, record=record, audit_event=audit_event)


def build_decision_for_incident(
    db: Session | None,
    detail: dict[str, Any],
    *,
    tenant_id: str | None = None,
    context_override: dict[str, Any] | None = None,
    persist: bool = False,
    emit_event: bool = False,
) -> dict[str, Any]:
    context = _build_incident_context(detail, tenant_id, context_override=context_override)
    plan = _build_plan(detail, context)
    model = _DecisionModel()
    agents = _build_swarm_agents(context)
    decision = decide(context, plan, model=model, agents=agents, db=None)
    if persist:
        return _persist_decision_artifacts(db, detail, context, plan, decision, emit_event=emit_event)
    return _build_response(detail=detail, context=context, plan=plan, decision=decision)


class DecisionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.incident_service = IncidentDetailService(db)

    def latest_record(self, incident_id: UUID, tenant_id: str | None = None) -> DecisionRecord | None:
        from app.models.decision_record import DecisionRecord

        stmt = select(DecisionRecord).where(DecisionRecord.incident_id == incident_id)
        if tenant_id:
            stmt = stmt.where(DecisionRecord.tenant_id == tenant_id)
        stmt = stmt.order_by(DecisionRecord.created_at.desc())
        return self.db.execute(stmt).scalars().first()

    def get_decision(self, incident_id: UUID, tenant_id: str | None = None, context_override: dict[str, Any] | None = None) -> dict[str, Any]:
        detail = self.incident_service.get_incident_detail(incident_id, tenant_id=tenant_id)
        latest = self.latest_record(incident_id, tenant_id=tenant_id)
        if latest is not None:
            return _build_response(
                detail=detail,
                context=_build_incident_context(detail, tenant_id, context_override=context_override),
                plan=latest.output.get("plan", {}) if isinstance(latest.output, dict) else {},
                decision=latest.output if isinstance(latest.output, dict) else {},
                record=latest,
                audit_event=None,
            )
        return build_decision_for_incident(self.db, detail, tenant_id=tenant_id, context_override=context_override, persist=False, emit_event=False)

    def preview_decision(self, incident_id: UUID, tenant_id: str | None = None, context_override: dict[str, Any] | None = None) -> dict[str, Any]:
        return self.get_decision(incident_id, tenant_id=tenant_id, context_override=context_override)

    def record_decision(
        self,
        *,
        detail: dict[str, Any],
        decision: dict[str, Any],
        tenant_id: str | None = None,
        context_override: dict[str, Any] | None = None,
        emit_event: bool = True,
    ) -> dict[str, Any]:
        context = _build_incident_context(detail, tenant_id, context_override=context_override)
        plan = decision.get("plan") or _build_plan(detail, context)
        return _persist_decision_artifacts(self.db, detail, context, plan, decision, emit_event=emit_event)
