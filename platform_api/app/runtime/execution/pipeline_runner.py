from __future__ import annotations

from typing import Any

from app.ai.pipeline import run_pipeline
from app.domain.autonomy.action_contracts import ExecutionEnvelope
from app.runtime.autonomy.execution_engine import execute as execute_action
from app.runtime.autonomy.policy_engine import evaluate_policy
from app.runtime.events.emitter import emit_runtime_event


def _trace_context(job: dict[str, Any]) -> dict[str, Any]:
    payload = dict(job.get("payload") or {})
    trace_context = dict(payload.get("trace_context") or {})
    if payload.get("request_id"):
        trace_context.setdefault("request_id", str(payload["request_id"]))
    if payload.get("correlation_id"):
        trace_context.setdefault("correlation_id", str(payload["correlation_id"]))
    return trace_context


def _job_context(job: dict[str, Any]) -> dict[str, Any]:
    payload = dict(job.get("payload") or {})
    context = dict(payload.get("context") or {})
    if "incident_id" not in context and payload.get("incident_id"):
        context["incident_id"] = payload.get("incident_id")
    if "tenant_id" not in context and job.get("tenant_id"):
        context["tenant_id"] = job.get("tenant_id")
    if "environment" not in context and job.get("environment"):
        context["environment"] = job.get("environment")
    if payload.get("summary") and "summary" not in context:
        context["summary"] = payload.get("summary")
    if payload.get("action") and "action" not in context:
        context["action"] = payload["action"]
    return context


def _policy_decision(policy_result: Any) -> tuple[str, str]:
    if isinstance(policy_result, dict):
        decision = str(policy_result.get("decision") or "allow")
        reason = str(policy_result.get("reason") or "")
        return decision, reason
    if policy_result is True:
        return "allow", ""
    if policy_result is False:
        return "blocked", "policy rejected action"
    if isinstance(policy_result, str):
        normalized = policy_result.strip().lower()
        if normalized in {"requires_approval", "approval_required", "require_approval"}:
            return "require_approval", policy_result
        if normalized in {"blocked", "deny", "denied", "false"}:
            return "blocked", policy_result
        if normalized in {"allow", "allowed", "true"}:
            return "allow", policy_result
        return normalized, policy_result
    return "allow", ""


def _build_execution_envelope(action: str, context: dict[str, Any], decision: str, reason: str, policy_result: Any) -> ExecutionEnvelope:
    allowed = decision == "allow"
    requires_approval = decision == "require_approval"
    return ExecutionEnvelope(
        action=action,
        type="autonomy_action",
        policy_result=policy_result,
        allowed=allowed,
        requires_approval=requires_approval,
        approved=allowed,
        reason=reason or decision,
        context=context,
        policy_context={
            "decision": decision,
            "reason": reason,
        },
    )


def run_pipeline_for_job(db, job: dict[str, Any]) -> dict[str, Any]:
    payload = dict(job.get("payload") or {})
    job_type = str(job.get("job_type") or payload.get("job_type") or "analysis")
    context = _job_context(job)
    trace_context = _trace_context(job)
    environment = str(job.get("environment") or context.get("environment") or "dev")
    anchors = dict(payload.get("anchors") or {})
    if context.get("incident_id"):
        anchors.setdefault("incident_id", str(context["incident_id"]))
    if job.get("id"):
        anchors.setdefault("job_id", str(job["id"]))

    emit_runtime_event(
        db,
        event_type="Analysis.Job.Started",
        environment=environment,
        anchors=anchors,
        status="running",
        metadata={"job_type": job_type, "partition_key": job.get("partition_key")},
        data={"context": context},
        trace_context=trace_context,
    )

    if job_type in {"analysis", "incident_analysis"}:
        from app.services.decision_service import DecisionService

        result = run_pipeline(context, db=db)
        decision = result.get("decision") if isinstance(result, dict) else None
        plan = result.get("plan") if isinstance(result, dict) else None
        if db is not None and decision and context.get("incident_id"):
            try:
                detail = {
                    "sys_id": context.get("incident_id"),
                    "number": context.get("incident_id"),
                    "priority": context.get("priority", 3),
                    "correlation_id": context.get("correlation_id"),
                    "execution_context": context,
                    "breach_risk": {"score": float(context.get("chaos_score", 0.0) or 0.0), "label": context.get("risk", "low")},
                    "correlation_confidence": [],
                }
                DecisionService(db).record_decision(
                    detail=detail,
                    decision={
                        **decision,
                        "plan": plan or {},
                    },
                    tenant_id=str(context.get("tenant_id") or "default"),
                    context_override=context,
                    emit_event=True,
                )
            except Exception:
                pass
        emit_runtime_event(
            db,
            event_type="Analysis.Job.Completed.Success",
            environment=environment,
            anchors=anchors,
            status="success",
            metadata={"job_type": job_type},
            data={"result": result},
            trace_context=trace_context,
        )
        return {"status": "completed", "result": result}

    if job_type == "autonomy_action":
        action = str(payload.get("action") or context.get("action") or "do_nothing")
        policy = evaluate_policy(action, context)
        decision, reason = _policy_decision(policy)
        envelope = _build_execution_envelope(action, context, decision, reason, policy)
        if decision == "blocked":
            emit_runtime_event(
                db,
                event_type="ActionBlocked",
                environment=environment,
                anchors=anchors,
                status="failed",
                metadata={"job_type": job_type, "action": action},
                data={"reason": reason},
                trace_context=trace_context,
            )
            return {"status": "blocked", "action": action, "reason": reason}
        if decision == "require_approval":
            emit_runtime_event(
                db,
                event_type="ActionPendingApproval",
                environment=environment,
                anchors=anchors,
                status="pending",
                metadata={"job_type": job_type, "action": action},
                data={"reason": reason},
                trace_context=trace_context,
            )
            return {"status": "pending_approval", "action": action, "reason": reason}

        result = execute_action(action, context, db=db, envelope=envelope)
        emit_runtime_event(
            db,
            event_type="ActionExecuted",
            environment=environment,
            anchors=anchors,
            status="success" if result.get("success") else "failed",
            metadata={"job_type": job_type, "action": action},
            data={"result": result},
            trace_context=trace_context,
        )
        return {"status": "executed", "action": action, "result": result}

    emit_runtime_event(
        db,
        event_type="Analysis.Job.Completed.Success",
        environment=environment,
        anchors=anchors,
        status="success",
        metadata={"job_type": job_type},
        data={"message": "unsupported job routed to no-op"},
        trace_context=trace_context,
    )
    return {"status": "completed", "message": "job ignored"}
