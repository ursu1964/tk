from __future__ import annotations

from math import sqrt


def evaluate_backtest(results: list[dict], threshold: float = 0.0) -> dict:
    if not results:
        return {
            "mae": 0.0,
            "rmse": 0.0,
            "max_error": 0.0,
            "missed_spikes": 0,
            "directional_accuracy": 0.0,
            "surge_detection_recall": 0.0,
            "false_negative_rate": 0.0,
        }

    errors = [abs(item["pred"] - item["actual"]) for item in results]
    squared = [(item["pred"] - item["actual"]) ** 2 for item in results]
    mae = sum(errors) / len(errors)
    rmse = sqrt(sum(squared) / len(squared))
    max_error = max(errors)

    missed_spikes = 0
    true_spikes = 0
    detected_spikes = 0
    direction_hits = 0

    for item in results:
        actual = item["actual"]
        pred = item["pred"]
        if actual > threshold:
            true_spikes += 1
            if pred > threshold:
                detected_spikes += 1
            else:
                missed_spikes += 1
        if (pred >= item["window"][-1]) == (actual >= item["window"][-1]):
            direction_hits += 1

    surge_recall = (detected_spikes / true_spikes) if true_spikes else 1.0
    fnr = (missed_spikes / true_spikes) if true_spikes else 0.0
    directional_accuracy = direction_hits / len(results)

    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "max_error": round(max_error, 4),
        "missed_spikes": missed_spikes,
        "directional_accuracy": round(directional_accuracy, 4),
        "surge_detection_recall": round(surge_recall, 4),
        "false_negative_rate": round(fnr, 4),
    }
