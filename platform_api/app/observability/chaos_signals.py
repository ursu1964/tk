from __future__ import annotations


def reopen_instability(incidents: list) -> float:
    total = len(incidents)
    reopened = sum(1 for item in incidents if getattr(item, "reopen_count", 0) > 0)
    return round(reopened / total, 4) if total else 0.0


def volatility(series: list[dict]) -> float:
    values = [float(item["value"]) for item in series if item.get("value") is not None]
    if len(values) < 2:
        return 0.0

    diffs = [abs(values[index] - values[index - 1]) for index in range(1, len(values))]
    return round(sum(diffs) / len(diffs), 4) if diffs else 0.0


def chaos_score(*, instability: float, volatility_value: float, anomaly: float) -> float:
    normalized_volatility = min(1.0, volatility_value / max(1.0, volatility_value + 10.0))
    return round(
        (0.4 * instability) + (0.3 * normalized_volatility) + (0.3 * abs(anomaly)),
        4,
    )
