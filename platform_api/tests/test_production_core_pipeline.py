from __future__ import annotations

from app.ai.pipeline import run_pipeline


def test_run_pipeline_builds_graph_reasoning_and_shadow_execution() -> None:
    result = run_pipeline(
        {
            "incident_id": "inc-42",
            "incident_detail": {
                "sys_id": "inc-42",
                "number": "INC042",
                "priority": 1,
            },
            "context": {"priority": 1, "chaos_score": 0.82, "pressure": 92, "entropy": 0.61},
            "nodes": [
                {"node_id": "server:db", "kind": "server", "features": {"chaos": 0.9, "pressure": 0.8, "entropy": 0.5, "priority": 1}},
                {"node_id": "application:api", "kind": "application", "features": {"chaos": 0.4, "pressure": 0.5, "entropy": 0.2, "priority": 1}},
            ],
            "edges": [{"source": "server:db", "target": "application:api", "weight": 0.8}],
            "shadow_mode": True,
        }
    )

    assert result["graph"]["node_count"] == 2
    assert result["embedding"]["global_embedding"]
    assert result["decision"]["advisory_only"] is True
    assert result["result"]["status"] == "shadow"
    assert result["memory"]["incident_id"] == "inc-42"
    assert result["feedback"]["status"] == "shadow"
