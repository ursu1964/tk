from __future__ import annotations

from app.ai.hybrid.pipeline import build_hybrid_reasoning


def test_hybrid_reasoning_builds_shadow_only_recommendation() -> None:
    result = build_hybrid_reasoning(
        incident_detail={"sys_id": "inc-1", "number": "INC001"},
        context={"priority": 2, "scenario_description": "Restart db after latency spike"},
        topology={
            "system_chaos": 0.7,
            "graph": {"server:db": ["application:api"]},
            "base_chaos": {"server:db": 0.6, "application:api": 0.3},
            "effective_chaos": {"server:db": 0.9, "application:api": 0.45},
        },
        forecast={"trend": "increasing", "peak": 82.3, "confidence": 0.74},
        anomaly_summary={"confidence": 0.66, "risk_band": "medium"},
        advisory={
            "recommended_action": "Restart service",
            "risk": "medium",
            "priority_order": ["INC001", "primary", "cascade_failure"],
        },
        shadow_ai_plan={"action": "restart_db", "advisory_only": True},
    )

    assert result["status"] == "shadow"
    assert result["recommendation"]["advisory_only"] is True
    assert result["graph_summary"]["dominant_node"] in {"server:db", "application:api"}
    assert "explanation" in result["semantic"]
    assert result["semantic"]["approval_required"] is True
    assert result["semantic"]["human_approval_required"] is True
    assert isinstance(result["semantic"]["business_value"], str)
    assert isinstance(result["semantic"]["safe_alternatives"], list)
    assert isinstance(result["semantic"]["why_this_matters"], str)
    assert isinstance(result["recommendation"]["business_value"], str)
    assert isinstance(result["recommendation"]["safe_alternatives"], list)
    assert isinstance(result["recommendation"]["why_this_matters"], str)
