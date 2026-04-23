from __future__ import annotations


def decide(context: dict) -> list[str]:
    decisions: list[str] = []

    if context.get("zone") == "CRITICAL":
        decisions.append("ESCALATE_ONCALL")

    if context.get("chaos_score", 0) > 0.8:
        decisions.append("DEEP_ANALYSIS")

    if context.get("instability", 0) > 0.5:
        decisions.append("CHANGE_FREEZE")

    if context.get("ml_anomaly_score", 0) >= 0.5:
        decisions.append("DEEP_ANALYSIS")

    if context.get("ml_forecast_peak", 0) >= 85 and context.get("environment") == "prod":
        decisions.append("CHANGE_FREEZE")

    if context.get("pressure", 0) > 70:
        decisions.append("SCALE_ANALYTICS_WORKERS")

    return decisions
