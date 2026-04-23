from __future__ import annotations

from typing import Any


def _slope(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    xs = list(range(len(values)))
    mean_x = sum(xs) / len(xs)
    mean_y = sum(values) / len(values)
    numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, values))
    denominator = sum((x - mean_x) ** 2 for x in xs)
    return numerator / denominator if denominator else 0.0


def _clamp(value: float, lower: float = 0.0, upper: float = 1.0) -> float:
    return max(lower, min(upper, value))


def build_predictive_insight(
    *,
    prediction_models: dict[str, Any],
    simulation: dict[str, Any],
    context: dict[str, Any],
    scenario_code: str,
    steps: int,
) -> dict[str, Any]:
    history = list(simulation.get("history") or [])
    entropy_history = [
        float(item.get("metrics", {}).get("chaos_score", item.get("chaos_score", 0.0)) or 0.0)
        for item in history
        if isinstance(item, dict)
    ]
    if not entropy_history:
        entropy_history = [float(context.get("entropy", context.get("chaos_score", 0.0)) or 0.0)]

    entropy_current = float(entropy_history[-1])
    entropy_trend = _slope(entropy_history)
    entropy_forecast = _clamp(entropy_current + (entropy_trend * min(5, max(1, steps))))

    lstm_output = dict(prediction_models.get("lstm") or {})
    chaos_output = dict(prediction_models.get("chaos") or {})
    predicted_load = _clamp(float(lstm_output.get("sequence_score", 0.0) or 0.0) / max(1.0, float(steps) * 2.0))
    chaos_score = _clamp(float(chaos_output.get("chaos_score", context.get("chaos_score", 0.0)) or 0.0))

    risk_score = _clamp((entropy_forecast * 0.35) + (predicted_load * 0.30) + (chaos_score * 0.35))
    if risk_score >= 0.80:
        classification = "high"
    elif risk_score >= 0.45:
        classification = "medium"
    else:
        classification = "low"

    if risk_score >= 0.80:
        proactive_action = "scale_resources"
    elif entropy_forecast >= 0.60 or chaos_score >= 0.60:
        proactive_action = "stabilize_cluster"
    else:
        proactive_action = "monitor"

    signals = [
        f"entropy_trend:{round(entropy_trend, 4)}",
        f"entropy_forecast:{round(entropy_forecast, 4)}",
        f"predicted_load:{round(predicted_load, 4)}",
        f"chaos_score:{round(chaos_score, 4)}",
    ]

    return {
        "scenario_code": scenario_code,
        "lstm_prediction": {
            "predicted_load": round(predicted_load, 4),
            "trend": lstm_output.get("trend"),
            "confidence": float(lstm_output.get("confidence", 0.0) or 0.0),
            "model": lstm_output.get("family", "lstm"),
        },
        "entropy_forecast": {
            "current_entropy": round(entropy_current, 4),
            "trend": round(entropy_trend, 4),
            "forecast": round(entropy_forecast, 4),
        },
        "entropy_forecast_value": round(entropy_forecast, 4),
        "pre_incident_detection": {
            "risk_score": round(risk_score, 4),
            "classification": classification,
        },
        "chaos_signal": {
            "chaos_score": round(chaos_score, 4),
            "classification": chaos_output.get("classification", "stable"),
            "lyapunov_exponent": float(chaos_output.get("lyapunov_exponent", 0.0) or 0.0),
        },
        "proactive_advisory": {
            "proactive_action": proactive_action,
            "reason": "predictive_analysis",
            "advisory_only": classification != "low",
        },
        "risk_score": round(risk_score, 4),
        "chaos_score": round(chaos_score, 4),
        "predicted_load": round(predicted_load, 4),
        "entropy_current": round(entropy_current, 4),
        "entropy_trend": round(entropy_trend, 4),
        "signals": signals,
        "classification": classification,
    }
