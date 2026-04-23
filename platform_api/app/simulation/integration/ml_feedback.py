from __future__ import annotations


def build_ml_feedback(history: list[dict]) -> list[float]:
    return [float(len(item.get("incidents", []))) for item in history]
