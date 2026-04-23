from __future__ import annotations

from typing import Any


def _safe_number(value: Any, default: float = 0.0) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def build_feature_vector(*, incident_detail: dict, context: dict, topology: dict, simulation: dict) -> dict:
    related_servers = incident_detail.get("related_servers", []) or context.get("related_servers", []) or []
    related_applications = incident_detail.get("related_applications", []) or context.get("related_applications", []) or []
    related_events = incident_detail.get("related_events", []) or context.get("related_events", []) or []
    topology_intelligence = topology.get("topology_intelligence", topology)
    simulation_metrics = simulation.get("metrics", {}) if isinstance(simulation, dict) else {}

    reopen_count = _safe_number(incident_detail.get("reopen_count") or context.get("reopen_count"))
    business_duration = _safe_number(incident_detail.get("business_duration") or context.get("business_duration"))
    related_object_count = max(1.0, len(related_servers) + len(related_applications))
    dependency_degree = _safe_number(
        topology_intelligence.get("node_count")
        or topology.get("dependency_degree")
        or len(topology.get("hidden_dependencies", []) or [])
    )
    event_density = _safe_number(len(related_events) + _safe_number(simulation_metrics.get("propagation_count")))
    chaos = _safe_number(topology.get("system_chaos") or context.get("chaos_score") or simulation_metrics.get("chaos_score"))
    entropy = _safe_number(topology.get("entropy") or context.get("entropy") or simulation_metrics.get("entropy"))
    incident_rate = round((event_density + related_object_count) / max(1.0, business_duration / 12.0 + 1.0), 4)
    mean_resolution_time = round(max(1.0, business_duration or (24.0 + chaos * 18.0)), 4)
    reopen_rate = round(reopen_count / max(1.0, reopen_count + related_object_count), 4)

    return {
        "incident_rate": incident_rate,
        "mean_resolution_time": mean_resolution_time,
        "entropy": round(entropy, 4),
        "chaos": round(chaos, 4),
        "reopen_rate": reopen_rate,
        "dependency_degree": round(dependency_degree, 4),
        "event_density": round(event_density, 4),
        "priority": _safe_number(incident_detail.get("priority") or context.get("priority")),
        "impact": _safe_number(incident_detail.get("impact") or context.get("impact")),
        "urgency": _safe_number(incident_detail.get("urgency") or context.get("urgency")),
        "related_object_count": round(related_object_count, 4),
    }
