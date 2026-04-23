from __future__ import annotations


def collect_metrics(context: dict, *, action: str, phase: str, execution_result: dict | None = None) -> dict:
    latency = float(context.get("latency", 120.0) or 120.0)
    sla = float(context.get("sla", context.get("sla_score", 0.85)) or 0.85)
    incident_count = int(context.get("incident_count", 1) or 1)
    error_rate = float(context.get("error_rate", 0.0) or 0.0)

    if phase == "after" and execution_result and execution_result.get("success"):
        if action == "scale_resource":
            latency *= 0.85
            sla = min(1.0, sla + 0.06)
            incident_count = max(0, incident_count - 1)
        elif action == "restart_service":
            latency *= 0.9
            sla = min(1.0, sla + 0.04)
            incident_count = max(0, incident_count - 1)
        elif action == "reroute_traffic":
            latency *= 0.8
            sla = min(1.0, sla + 0.07)
    elif phase == "after":
        latency *= 1.05
        sla = max(0.0, sla - 0.03)
        incident_count += 1

    return {
        "sla": round(sla, 4),
        "incident_count": incident_count,
        "latency": round(latency, 4),
        "error_rate": round(error_rate, 4),
    }


def verify(context: dict, metrics: dict) -> dict:
    if metrics.get("sla", 0.0) < 0.7:
        return {"status": "fail", "reason": "sla below threshold"}
    if metrics.get("latency", 0.0) > float(context.get("latency_threshold", 250.0) or 250.0):
        return {"status": "degraded", "reason": "latency above threshold"}
    return {"status": "success", "reason": "control action verified"}


def compute_reward(before: dict, after: dict) -> float:
    reward = 0.0
    if float(after.get("sla", 0.0) or 0.0) >= float(before.get("sla", 0.0) or 0.0):
        reward += 10.0
    else:
        reward -= 20.0

    if int(after.get("incident_count", 0) or 0) < int(before.get("incident_count", 0) or 0):
        reward += 15.0

    if float(after.get("latency", 0.0) or 0.0) <= float(before.get("latency", 0.0) or 0.0):
        reward += 5.0
    else:
        reward -= 5.0

    return round(reward, 4)
