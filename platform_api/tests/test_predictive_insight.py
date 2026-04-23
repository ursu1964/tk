from __future__ import annotations

from app.prediction.insight import build_predictive_insight


def test_predictive_insight_builds_proactive_advisory() -> None:
    result = build_predictive_insight(
        prediction_models={
            "lstm": {
                "sequence_score": 0.96,
                "confidence": 0.84,
                "trend": "increasing",
                "family": "lstm_v1",
            },
            "chaos": {
                "chaos_score": 0.72,
                "classification": "chaotic",
                "lyapunov_exponent": 0.61,
                "family": "chaos_v1",
            },
        },
        simulation={
            "history": [
                {"metrics": {"chaos_score": 0.18}},
                {"metrics": {"chaos_score": 0.31}},
                {"metrics": {"chaos_score": 0.49}},
                {"metrics": {"chaos_score": 0.71}},
            ],
            "metrics": {"incident_reduction": 0.42},
        },
        context={"chaos_score": 0.63, "entropy": 0.57},
        scenario_code="cascade_failure",
        steps=6,
    )

    assert result["scenario_code"] == "cascade_failure"
    assert result["pre_incident_detection"]["classification"] in {"low", "medium", "high"}
    assert result["chaos_signal"]["classification"] == "chaotic"
    assert result["proactive_advisory"]["proactive_action"] in {"monitor", "stabilize_cluster", "scale_resources"}
    assert result["signals"]
