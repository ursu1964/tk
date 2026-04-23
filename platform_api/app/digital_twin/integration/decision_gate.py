from __future__ import annotations

from copy import deepcopy
from typing import Any

from app.digital_twin.engine.state import TwinState


def _build_state(context: dict[str, Any]) -> TwinState:
    state = TwinState()
    state.servers = dict(context.get("servers") or {})
    state.applications = dict(context.get("applications") or {})
    state.incidents = list(context.get("incidents") or [])
    state.metrics = dict(context.get("metrics") or {
        "cpu": float(context.get("cpu", 0.0) or 0.0),
        "latency": float(context.get("latency", 0.0) or 0.0),
        "error_rate": float(context.get("error_rate", 0.0) or 0.0),
    })
    state.dependencies = dict(context.get("dependencies") or {})
    state.entropy = float(context.get("entropy", 0.0) or 0.0)
    state.time = int(context.get("time", 0) or 0)
    return state


def simulate_action(state: TwinState, action: str) -> TwinState:
    simulated = deepcopy(state)
    metrics = dict(simulated.metrics or {})
    latency = float(metrics.get("latency", 0.0) or 0.0)
    error_rate = float(metrics.get("error_rate", 0.0) or 0.0)
    cpu = float(metrics.get("cpu", 0.0) or 0.0)

    if action == "scale_resource":
        cpu *= 0.7
        latency *= 0.8
        error_rate *= 0.9
    elif action == "restart_service":
        latency *= 0.9
        error_rate *= 0.85
        simulated.incidents = simulated.incidents[:-1] if simulated.incidents else []
    elif action == "reroute_traffic":
        latency *= 0.82
        error_rate *= 0.88
    elif action == "escalate":
        latency *= 1.02
        error_rate *= 0.98

    metrics["cpu"] = round(cpu, 4)
    metrics["latency"] = round(latency, 4)
    metrics["error_rate"] = round(error_rate, 4)
    simulated.metrics = metrics
    simulated.entropy = max(0.0, float(simulated.entropy) * 0.96)
    return simulated


def inject_chaos(state: TwinState) -> TwinState:
    chaotic = deepcopy(state)
    metrics = dict(chaotic.metrics or {})
    metrics["latency"] = round(float(metrics.get("latency", 0.0) or 0.0) * 2.0, 4)
    metrics["error_rate"] = round(float(metrics.get("error_rate", 0.0) or 0.0) + 0.2, 4)
    chaotic.metrics = metrics
    chaotic.entropy = round(float(chaotic.entropy) * 1.15 + 0.05, 4)
    return chaotic


def evaluate(state: TwinState) -> dict[str, Any]:
    metrics = dict(state.metrics or {})
    latency = float(metrics.get("latency", 0.0) or 0.0)
    error_rate = float(metrics.get("error_rate", 0.0) or 0.0)
    sla_breach = latency > 200.0 or error_rate > 0.2
    return {
        "sla_breach": sla_breach,
        "incident_count": len(state.incidents),
        "stability": round(max(0.0, 1.0 - error_rate), 4),
        "latency": round(latency, 4),
        "error_rate": round(error_rate, 4),
    }


def validate_decision(context: dict[str, Any], decision: dict[str, Any]) -> dict[str, Any]:
    state = _build_state(context)
    action = str(decision.get("action") or decision.get("recommended_action") or decision.get("final_action") or "monitor")
    simulated = simulate_action(state, action)
    metrics = evaluate(simulated)
    approved = not metrics["sla_breach"]
    return {
        "approved": approved,
        "action": action,
        "mode": "twin" if approved else "blocked",
        "metrics": metrics,
        "reason": "twin validation passed" if approved else "twin validation detected an SLA breach",
        "snapshot": simulated.snapshot(),
    }


def run_scenario(state: TwinState, actions: list[str]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    current = deepcopy(state)
    for action in actions:
        current = simulate_action(current, action)
        results.append(
            {
                "action": action,
                "state": current.snapshot(),
                "metrics": evaluate(current),
            }
        )
    return results


def replay(incident_id: str, timeline: list[dict[str, Any]]) -> TwinState:
    state = TwinState()
    state.incidents = [{"incident_id": incident_id, "event": "seed"}]
    for event in timeline:
        state.incidents.append(dict(event))
        state.entropy = round(float(state.entropy) * 0.98 + 0.01, 4)
    return state
