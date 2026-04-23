from __future__ import annotations


def run_lstm_model(features: dict, *, steps: int) -> dict:
    chaos = float(features.get("chaos", 0.0) or 0.0)
    entropy = float(features.get("entropy", 0.0) or 0.0)
    event_density = float(features.get("event_density", 0.0) or 0.0)
    incident_rate = float(features.get("incident_rate", 0.0) or 0.0)

    trend_seed = incident_rate + chaos * 1.6 + entropy * 0.7 + event_density * 0.12
    series: list[float] = []
    current = max(1.0, trend_seed)
    for index in range(max(4, min(14, steps))):
        drift = (chaos * 0.12) + (entropy * 0.05) + (event_density * 0.03) + (index * 0.04)
        current = round(current + drift, 4)
        series.append(current)

    trend = "increasing" if series[-1] >= series[0] else "decreasing"
    confidence = max(0.45, min(0.96, 0.88 - chaos * 0.14 - entropy * 0.04 + (0.08 if trend == "decreasing" else 0.0)))
    return {
        "family": "lstm",
        "version": "v1",
        "predicted_incidents_next_7_days": [round(value, 2) for value in series[:7]],
        "trend": trend,
        "sequence_score": round(series[-1], 4),
        "confidence": round(confidence, 4),
        "explanation": "Sequential trends are projected from incident rate, entropy, chaos, and event density.",
    }
