from __future__ import annotations


def _count_incidents(history: list[dict]) -> int:
    return sum(len(item.get("incidents", [])) for item in history)


def evaluate_outcomes(results: list[dict]) -> dict:
    if not results:
        return {
            "incident_reduction": 0.0,
            "sla_improvement": 0.0,
            "false_actions": 0,
            "propagation_count": 0,
            "total_incidents": 0,
            "peak": 0,
        }

    states = [item["state"] for item in results]
    total_incidents = _count_incidents(states)
    final_incidents = len(states[-1].get("incidents", []))
    peak = max((len(item.get("incidents", [])) for item in states), default=0)
    false_actions = sum(1 for item in results for action in item.get("decisions", []) if action == "DEEP_ANALYSIS")
    propagation_count = sum(len(item.get("state", {}).get("events", [])) for item in results)

    baseline = max(1, total_incidents)
    incident_reduction = max(0.0, round((baseline - final_incidents) / baseline, 4))
    sla_improvement = round(max(0.0, 1.0 - (final_incidents / max(1, len(states)))), 4)

    return {
        "incident_reduction": incident_reduction,
        "sla_improvement": sla_improvement,
        "false_actions": false_actions,
        "propagation_count": propagation_count,
        "total_incidents": total_incidents,
        "peak": peak,
    }
