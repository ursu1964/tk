from __future__ import annotations

from app.prediction.anomaly import build_prediction_anomaly_summary


def test_prediction_anomaly_summary_detects_swarm_conflict():
    summary = build_prediction_anomaly_summary(
        forecast={
            "points": [
                {"value": 10},
                {"value": 14},
                {"value": 18},
            ],
            "trend": "increasing",
            "peak": 18,
            "mean": 14,
            "confidence": 0.7,
        },
        ranked_scenarios=[
            {"recommended_action": "restart_service"},
            {"recommended_action": "scale_cluster"},
            {"recommended_action": "failover"},
        ],
    )

    assert summary["swarm"]["advisory_only"] is True
    assert summary["advisory_only"] is True
    assert summary["risk_level"] in {"medium", "high", "critical"}
    assert summary["signals"]
