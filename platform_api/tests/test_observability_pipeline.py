from __future__ import annotations

from app.ai.pipeline import run_pipeline
from app.core.metrics import record_decision, record_pipeline_run


def test_pipeline_emits_observability_friendly_result() -> None:
    record_pipeline_run()
    record_decision("do_nothing")

    result = run_pipeline(
        {
            "incident_id": "inc-obs-1",
            "incident_detail": {"sys_id": "inc-obs-1", "priority": 2},
            "context": {"priority": 2, "chaos_score": 0.3, "pressure": 35, "entropy": 0.2},
            "nodes": [{"node_id": "server:db", "kind": "server", "features": {"chaos": 0.2, "pressure": 0.3, "entropy": 0.1, "priority": 2}}],
            "edges": [],
            "shadow_mode": True,
        }
    )

    assert result["feedback"]["status"] == "shadow"
    assert result["memory"]["incident_id"] == "inc-obs-1"
