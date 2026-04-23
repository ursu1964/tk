from __future__ import annotations


def evaluate_runbook_effectiveness(results: dict, threshold: float = 0.2) -> dict:
    sla_improvement = float(results.get("sla_improvement", 0.0) or 0.0)
    effective = sla_improvement >= threshold
    return {
        "effective": effective,
        "sla_improvement": sla_improvement,
        "threshold": threshold,
    }
