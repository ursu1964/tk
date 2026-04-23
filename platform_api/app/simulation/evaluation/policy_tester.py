from __future__ import annotations

from app.runtime.autonomy.decision_engine import decide


def extract_context(state: dict) -> dict:
    pressure = int(state.get("metrics", {}).get("pressure", 0))
    incidents = state.get("incidents", [])
    chaos_score = min(1.0, round((pressure / 100.0) + (len(incidents) / 20.0), 2))
    instability = min(1.0, round(chaos_score * 0.7 + (0.2 if len(incidents) > 3 else 0.0), 2))
    return {
        "environment": state.get("environment", "local"),
        "zone": "CRITICAL" if pressure > 70 or len(incidents) > 5 else "ELEVATED" if pressure > 40 else "STABLE",
        "pressure": pressure,
        "chaos_score": chaos_score,
        "instability": instability,
        "ml_anomaly_score": min(1.0, round(len(incidents) / 10.0, 2)),
        "ml_forecast_peak": pressure + 10,
    }


def test_policy(policy, simulation_history: list[dict]) -> list[dict]:
    results: list[dict] = []
    for state in simulation_history:
        context = extract_context(state)
        decisions = policy(context) if callable(policy) else decide(context)
        results.append({"state": state, "context": context, "decisions": decisions})
    return results
