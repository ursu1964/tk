from __future__ import annotations

from app.services.cognitive_service import CognitiveService


def test_cognitive_service_runs_shadow_first_and_stores_memory() -> None:
    stored: list[tuple[str, dict]] = []

    def memory_sink(context_type: str, data: dict) -> dict:
        stored.append((context_type, data))
        return {"context_type": context_type, "data": data, "id": "memory-1"}

    def retrain_fn(series: list[float]) -> dict:
        return {"status": "trained", "series_length": len(series)}

    service = CognitiveService(db=None, tenant_id="default")
    result = service.run(
        {
            "incident_id": "inc-1",
            "incident_detail": {
                "sys_id": "inc-1",
                "number": "INC001",
                "priority": 1,
            },
            "context": {"priority": 1, "chaos_score": 0.8},
            "nodes": [
                {"node_id": "server:db", "kind": "server", "features": {"chaos": 0.9, "pressure": 0.8}},
                {"node_id": "application:api", "kind": "application", "features": {"chaos": 0.5, "pressure": 0.4}},
            ],
            "edges": [{"source": "server:db", "target": "application:api", "weight": 0.8}],
            "scenario_code": "cascade_failure",
            "steps": 4,
            "chaos_intensity": 0.8,
            "series": [10.0, 12.0, 15.0, 18.0],
        },
        retrain_fn=retrain_fn,
        memory_sink=memory_sink,
    )

    assert result["status"] == "completed"
    assert result["gnn"]["root_cause"]["root_node"] == "server:db"
    assert result["hybrid_reasoning"]["recommendation"]["advisory_only"] is True
    assert result["plan"]["status"] in {"shadow", "blocked"}
    assert result["retraining"]["status"] == "trained"
    assert stored and stored[0][0] == "cognitive_run"
