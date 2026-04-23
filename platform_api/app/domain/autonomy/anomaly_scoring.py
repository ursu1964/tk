from __future__ import annotations

from math import sqrt


def score_anomaly(*, series: list[float], forecast: dict) -> dict:
    cleaned = [max(0.0, float(item)) for item in series if item is not None]
    if not cleaned:
        return {
            "score": 0.0,
            "level": "low",
            "signals": ["insufficient time series data"],
        }

    mean_value = sum(cleaned) / len(cleaned)
    variance = sum((item - mean_value) ** 2 for item in cleaned) / max(1, len(cleaned))
    volatility = sqrt(variance)
    latest = cleaned[-1]
    forecast_peak = forecast.get("peak", latest)

    deviation = abs(latest - mean_value) / max(1.0, mean_value)
    pressure_gap = max(0.0, (forecast_peak - mean_value) / max(1.0, forecast_peak))
    score = min(1.0, round((deviation * 0.55) + (pressure_gap * 0.3) + (volatility / max(1.0, mean_value + 1.0)) * 0.25, 2))

    if score >= 0.75:
        level = "critical"
    elif score >= 0.5:
        level = "high"
    elif score >= 0.25:
        level = "medium"
    else:
        level = "low"

    signals = []
    if latest >= forecast_peak * 0.9:
        signals.append("latest pressure is near forecast peak")
    if volatility > mean_value * 0.4:
        signals.append("series volatility is elevated")
    if deviation > 0.3:
        signals.append("current value is deviating from baseline")

    if not signals:
        signals.append("series remains within stable bounds")

    return {
        "score": score,
        "level": level,
        "signals": signals,
    }
