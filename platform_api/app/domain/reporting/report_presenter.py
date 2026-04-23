from __future__ import annotations

RISK_RANKS = {
    "low": 0,
    "medium": 1,
    "high": 2,
    "critical": 3,
}


def highest_risk(*levels: str) -> str:
    selected = "low"
    for level in levels:
        if RISK_RANKS.get(level, 0) > RISK_RANKS.get(selected, 0):
            selected = level
    return selected


def build_headline(
    *,
    overall_risk: str,
    predicted_breaches: float,
    top_hotspot_server: str | None,
) -> str:
    if overall_risk in {"high", "critical"}:
        return "Operational risk is elevated and requires active capacity and breach mitigation."

    if predicted_breaches >= 3:
        return "Breach pressure is rising and near-term SLA performance needs attention."

    if top_hotspot_server:
        return f"Operational posture is stable, but {top_hotspot_server} should stay under watch."

    return "Operational posture is stable but should be monitored for hotspot concentration."
