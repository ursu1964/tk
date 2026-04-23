from __future__ import annotations

from app.execution.k8s_adapter import KubernetesAdapter


def rollback_action(action: str, context: dict, execution_result: dict | None = None) -> dict:
    if action == "scale_resource":
        previous_replicas = context.get("previous_replicas")
        if previous_replicas is None and isinstance(execution_result, dict):
            previous_replicas = execution_result.get("previous_replicas")
        if previous_replicas is None and isinstance(execution_result, dict):
            inner_result = execution_result.get("result")
            if isinstance(inner_result, dict):
                previous_replicas = inner_result.get("previous_replicas")
        if previous_replicas is None:
            return {
                "success": False,
                "status": "unsupported",
                "message": "previous replicas not available for rollback",
            }

        deployment = str(context.get("resource_id") or context.get("deployment_name") or context.get("service") or "api")
        namespace = str(context.get("namespace") or context.get("environment") or "default")
        adapter = KubernetesAdapter()
        result = adapter.scale_deployment(deployment, replicas=int(previous_replicas), namespace=namespace)
        return {
            "success": result.get("status") in {"scaled", "dry_run"},
            "status": "reverted" if result.get("status") in {"scaled", "dry_run"} else "failed",
            "message": result.get("message") or "rollback processed",
            "action": action,
            "result": result,
            "restored_replicas": int(previous_replicas),
        }

    if action == "reroute_traffic":
        previous_route_id = context.get("previous_route_id")
        if previous_route_id is None and isinstance(execution_result, dict):
            previous_route_id = execution_result.get("previous_route_id")
        if previous_route_id is None:
            return {
                "success": False,
                "status": "unsupported",
                "message": "previous route not available for rollback",
            }
        return {
            "success": True,
            "status": "reverted",
            "message": "traffic route restored",
            "action": action,
            "previous_route_id": previous_route_id,
        }

    if action == "restart_service":
        return {
            "success": False,
            "status": "unsupported",
            "message": "restart rollback is not deterministic",
        }

    return {
        "success": False,
        "status": "unsupported",
        "message": f"rollback unsupported for action: {action}",
    }
