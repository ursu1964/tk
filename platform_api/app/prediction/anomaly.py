from __future__ import annotations

from app.digital_twin.integration.anomaly_detector import detect_swarm_anomalies
from app.domain.autonomy.anomaly_scoring import score_anomaly


def build_prediction_anomaly_summary(*, forecast: dict, ranked_scenarios: list[dict]) -> dict:
    forecast_points = [float(point.get("value", 0.0) or 0.0) for point in forecast.get("points", []) if point is not None]
    prediction = score_anomaly(series=forecast_points, forecast=forecast)
    scenario_actions = [item.get("recommended_action") for item in ranked_scenarios if item.get("recommended_action")]
    swarm = detect_swarm_anomalies(scenario_actions)
    advisory_only = bool(prediction["level"] in {"high", "critical"} or swarm["advisory_only"])
    signals = list(dict.fromkeys([*prediction["signals"], *([f"swarm {swarm['anomaly_score']}"] if swarm["anomaly_score"] else [])]))
    if not signals:
        signals = ["stable"]

    if prediction["level"] in {"high", "critical"}:
        risk_level = prediction["level"]
    elif swarm["advisory_only"]:
        risk_level = "medium"
    else:
        risk_level = "low"

    return {
        "prediction": prediction,
        "swarm": swarm,
        "risk_level": risk_level,
        "advisory_only": advisory_only,
        "signals": signals,
    }
