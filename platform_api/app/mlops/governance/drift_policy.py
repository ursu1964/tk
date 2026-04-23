from __future__ import annotations


def detect_drift(*, baseline: dict, current: dict) -> dict:
    baseline_mae = float(baseline.get("mae", 0.0) or 0.0)
    current_mae = float(current.get("mae", 0.0) or 0.0)
    drift_score = 0.0 if baseline_mae <= 0 else max(0.0, min(1.0, (current_mae - baseline_mae) / max(1.0, baseline_mae)))
    return {
        "drift_score": round(drift_score, 4),
        "breach": drift_score > 0.3,
    }
