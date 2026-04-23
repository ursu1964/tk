from __future__ import annotations


def passes_thresholds(metrics: dict, model=None) -> bool:
    if float(metrics.get("mae", 999) or 999) >= 10:
        return False
    if float(metrics.get("missed_spikes", 999) or 999) >= 5:
        return False
    if model is not None and float(getattr(model, "drift_score", 0.0) or 0.0) > 0.3:
        return False
    return True


def requires_approval(model) -> bool:
    return getattr(model, "environment", "local") == "prod"


def promote_model(model, metrics: dict) -> str:
    if not passes_thresholds(metrics, model):
        return "REJECTED"
    if requires_approval(model):
        return "PENDING"
    return "ACTIVE"
