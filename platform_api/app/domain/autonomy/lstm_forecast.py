from __future__ import annotations

from math import sqrt


def _normalize(series: list[float]) -> list[float]:
    if not series:
        return []
    peak = max(series)
    if peak <= 0:
        return [0.0 for _ in series]
    return [round(value / peak, 4) for value in series]


def _denormalize(value: float, peak: float) -> float:
    return round(value * peak, 2)


def build_lstm_forecast(*, series: list[float], horizon: int = 6) -> dict:
    cleaned = [max(0.0, float(item)) for item in series if item is not None]
    if not cleaned:
        return {
            "signal_code": "pressure",
            "horizon": horizon,
            "input_series": [],
            "points": [],
            "trend": "stable",
            "confidence": 0.0,
            "peak": 0.0,
            "mean": 0.0,
        }

    peak = max(cleaned)
    normalized = _normalize(cleaned)
    alpha = 0.65
    hidden = normalized[0]
    outputs: list[float] = []

    for value in normalized:
        hidden = (alpha * hidden) + ((1 - alpha) * value)
        outputs.append(hidden)

    last = outputs[-1]
    velocity = 0.0
    if len(outputs) > 1:
        velocity = outputs[-1] - outputs[-2]

    forecast_points = []
    projected = last
    for step in range(1, horizon + 1):
        projected = max(0.0, min(1.5, projected + velocity * 0.8))
        confidence = max(0.2, 1.0 - (step * 0.08))
        forecast_points.append(
            {
                "step": step,
                "value": _denormalize(projected, peak),
                "lower": _denormalize(max(0.0, projected - 0.12), peak),
                "upper": _denormalize(projected + 0.12, peak),
                "confidence": round(confidence, 2),
            }
        )
        velocity *= 0.88

    mean_value = sum(cleaned) / len(cleaned)
    trend_delta = cleaned[-1] - cleaned[0]
    trend = "rising" if trend_delta > 0.5 else "falling" if trend_delta < -0.5 else "stable"
    volatility = 0.0
    if len(cleaned) > 1:
        variance = sum((item - mean_value) ** 2 for item in cleaned) / len(cleaned)
        volatility = sqrt(variance)

    confidence = max(0.15, min(0.95, 1.0 - (volatility / (peak + 1.0)) * 0.6))

    return {
        "signal_code": "pressure",
        "horizon": horizon,
        "input_series": cleaned,
        "points": forecast_points,
        "trend": trend,
        "confidence": round(confidence, 2),
        "peak": round(peak, 2),
        "mean": round(mean_value, 2),
    }
