from __future__ import annotations

from app.domain.autonomy.action_contracts import ExecutionEnvelope
from app.core.logging import get_logger
from app.execution.k8s_adapter import KubernetesAdapter
from app.runtime.queues.base_queue import BaseQueue
from app.runtime.partitioning.partition_strategy import build_partition

logger = get_logger(__name__)


def send_alert(context: dict) -> dict:
    logger.warning("autonomy escalation requested: %s", context.get("summary"))
    return {"success": True, "channel": "oncall", "message": "alert queued"}


def enqueue_analysis_job(db, context: dict) -> dict:
    queue = BaseQueue(db)
    job_id = queue.enqueue(
        job_type="analytics",
        payload={
            "scope": "autonomy",
            "source": "autonomy",
            "reason": context.get("summary", "autonomy deep analysis"),
        },
        partition_key=build_partition(context.get("environment", "local"), "analytics", 2),
        environment=context.get("environment", "local"),
        priority=2,
    )
    return {"success": True, "job_id": str(job_id), "message": "analysis job queued"}


def apply_change_freeze(context: dict) -> dict:
    logger.warning("autonomy change freeze requested for zone=%s", context.get("zone"))
    return {"success": True, "message": "change freeze recorded"}


def scale_workers(context: dict) -> dict:
    deployment_name = context.get("deployment_name") or context.get("service") or "api"
    namespace = context.get("namespace") or context.get("environment") or "default"
    replicas = int(context.get("replicas") or 5)
    adapter = KubernetesAdapter()
    current = adapter.get_deployment_scale(deployment_name, namespace=namespace)
    result = adapter.scale_deployment(deployment_name, replicas=replicas, namespace=namespace)
    logger.warning("autonomy scale request processed: %s", result)
    return {
        "success": result.get("status") == "scaled",
        "message": result.get("message") or result.get("status", "scale request processed"),
        "previous_replicas": current.get("replicas"),
        "result": result,
    }


def rollback_scale_workers(context: dict) -> dict:
    deployment_name = context.get("deployment_name") or context.get("service") or "api"
    namespace = context.get("namespace") or context.get("environment") or "default"
    previous_replicas = context.get("previous_replicas")
    if previous_replicas is None and isinstance(context.get("result"), dict):
        outer_result = context.get("result") or {}
        previous_replicas = outer_result.get("previous_replicas")
        if previous_replicas is None and isinstance(outer_result.get("result"), dict):
            previous_replicas = (outer_result.get("result") or {}).get("previous_replicas")
    if previous_replicas is None:
        return {"success": False, "status": "failed", "message": "previous replicas not available for rollback"}

    replicas = int(previous_replicas)
    adapter = KubernetesAdapter()
    result = adapter.scale_deployment(deployment_name, replicas=replicas, namespace=namespace)
    logger.warning("autonomy scale rollback processed: %s", result)
    return {
        "success": result.get("status") == "scaled",
        "status": "reverted" if result.get("status") == "scaled" else "failed",
        "message": result.get("message") or result.get("status", "rollback processed"),
        "result": result,
        "restored_replicas": replicas,
    }


def rollback_change_freeze(context: dict) -> dict:
    logger.warning("autonomy change freeze rollback requested for zone=%s", context.get("zone"))
    return {"success": True, "status": "reverted", "message": "change freeze lifted"}


def rollback_oncall_escalation(context: dict) -> dict:
    logger.warning("autonomy oncall escalation rollback requested for summary=%s", context.get("summary"))
    return {"success": True, "status": "reverted", "message": "follow-up resolution notification queued"}


def rollback_deep_analysis(context: dict) -> dict:
    logger.warning("autonomy deep analysis rollback requested; no cancel API available")
    return {"success": False, "status": "unsupported", "message": "deep analysis rollback not supported"}


def execute(action: str, context: dict, db=None, envelope: ExecutionEnvelope | dict | None = None) -> dict:
    resolved_envelope = envelope or context.get("_execution_envelope")
    if isinstance(resolved_envelope, dict):
        resolved_envelope = ExecutionEnvelope.model_validate(resolved_envelope)
    if not isinstance(resolved_envelope, ExecutionEnvelope):
        return {"success": False, "message": "execution envelope required"}

    if resolved_envelope.action != action:
        return {"success": False, "message": "execution envelope action mismatch"}

    if not resolved_envelope.allowed and not resolved_envelope.approved:
        return {"success": False, "message": "action not authorized"}

    if action == "ESCALATE_ONCALL":
        return send_alert(context)
    if action == "DEEP_ANALYSIS":
        if db is None:
            return {"success": False, "message": "database handle required for analysis job"}
        return enqueue_analysis_job(db, context)
    if action == "CHANGE_FREEZE":
        return apply_change_freeze(context)
    if action == "SCALE_ANALYTICS_WORKERS":
        return scale_workers(context)
    return {"success": False, "message": f"unsupported action: {action}"}


def rollback(action: str, context: dict, db=None, envelope: ExecutionEnvelope | dict | None = None) -> dict:
    resolved_envelope = envelope or context.get("_rollback_envelope") or context.get("_execution_envelope")
    if isinstance(resolved_envelope, dict):
        resolved_envelope = ExecutionEnvelope.model_validate(resolved_envelope)
    if not isinstance(resolved_envelope, ExecutionEnvelope):
        return {"success": False, "message": "execution envelope required"}

    if resolved_envelope.action != action:
        return {"success": False, "message": "execution envelope action mismatch"}

    if action == "ESCALATE_ONCALL":
        return rollback_oncall_escalation(context)
    if action == "DEEP_ANALYSIS":
        return rollback_deep_analysis(context)
    if action == "CHANGE_FREEZE":
        return rollback_change_freeze(context)
    if action == "SCALE_ANALYTICS_WORKERS":
        return rollback_scale_workers(context)
    return {"success": False, "status": "unsupported", "message": f"rollback unsupported for action: {action}"}
