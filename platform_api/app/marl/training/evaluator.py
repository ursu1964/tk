from __future__ import annotations


def evaluate_policy(metrics: dict) -> dict:
    return {
        "score": round(float(metrics.get("mean_reward", 0.0)), 4),
        "ready": float(metrics.get("mean_reward", 0.0)) >= 0.0,
    }

