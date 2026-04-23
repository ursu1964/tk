from __future__ import annotations

import statistics


def compute_anomaly(series: list[dict]) -> float:
    values = [float(item["value"]) for item in series if item.get("value") is not None]
    if len(values) < 10:
        return 0.0

    mean_value = statistics.mean(values)
    std_dev = statistics.stdev(values)
    if std_dev == 0:
        return 0.0

    current = values[0]
    return round((current - mean_value) / std_dev, 4)
