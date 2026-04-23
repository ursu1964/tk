from __future__ import annotations

from app.runtime.autonomy.decision_layer import build_decision_preview


def test_build_decision_preview_returns_ranked_decisions() -> None:
    preview = build_decision_preview(
        {
            "zone": "CRITICAL",
            "environment": "prod",
            "chaos_score": 0.84,
            "instability": 0.62,
            "pressure": 88,
            "ml_anomaly_score": 0.73,
            "ml_forecast_peak": 91,
            "ml_forecast_next_pressure": 89,
            "tenant_config": {"allowed_actions": ["ESCALATE_ONCALL", "DEEP_ANALYSIS"]},
        }
    )

    assert preview["context"]["zone"] == "CRITICAL"
    assert preview["decisions"]
    assert preview["decisions"][0]["rank"] == 1
    assert any(item["status"] in {"requires_approval", "approved", "blocked"} for item in preview["decisions"])
    assert any("Top ranked action" in item for item in preview["summary"])
