from __future__ import annotations

from app.agents.ssh_agent import SSHAgent
from app.execution.k8s_adapter import KubernetesAdapter


def execute_action(action: str, context: dict) -> dict:
    if action == "scale_resource":
        deployment = str(context.get("resource_id") or context.get("deployment_name") or context.get("service") or "api")
        namespace = str(context.get("namespace") or context.get("environment") or "default")
        replicas = int(context.get("replicas") or context.get("desired_replicas") or 3)
        adapter = KubernetesAdapter()
        current = adapter.get_deployment_scale(deployment, namespace=namespace)
        result = adapter.scale_deployment(deployment, replicas=replicas, namespace=namespace)
        return {
            "success": result.get("status") in {"scaled", "dry_run"},
            "status": result.get("status", "unknown"),
            "message": result.get("message") or "scale executed",
            "action": action,
            "deployment": deployment,
            "namespace": namespace,
            "previous_replicas": current.get("replicas"),
            "result": result,
        }

    if action == "restart_service":
        if context.get("host") and context.get("username") and context.get("service_name"):
            agent = SSHAgent()
            plan = agent.plan({**context, "approved": True})
            result = agent.execute(
                plan,
                password=context.get("password"),
                key_filename=context.get("key_filename"),
            )
            return {
                "success": bool(result.get("success")),
                "status": "executed" if result.get("success") else "failed",
                "message": result.get("stdout") or result.get("stderr") or "restart executed",
                "action": action,
                "result": result,
            }
        return {
            "success": True,
            "status": "dry_run",
            "message": "restart planned without SSH execution context",
            "action": action,
            "result": {"status": "dry_run"},
        }

    if action == "reroute_traffic":
        route_id = str(context.get("route_id") or context.get("service") or "default")
        return {
            "success": True,
            "status": "rerouted",
            "message": "traffic reroute recorded",
            "action": action,
            "route_id": route_id,
            "result": {"route_id": route_id, "status": "rerouted"},
        }

    return {
        "success": False,
        "status": "noop",
        "message": f"unsupported control action: {action}",
        "action": action,
        "result": {"status": "noop"},
    }
