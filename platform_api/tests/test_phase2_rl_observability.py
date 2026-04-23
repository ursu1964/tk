from __future__ import annotations

from app.ai import pipeline


def test_pipeline_emits_training_signals_from_observability(monkeypatch) -> None:
    recorded: list[tuple[str, float, dict]] = []

    def fake_record_metric_snapshot(db, *, tenant_id: str, metric_name: str, value: float, dimension=None, timestamp=None):
        recorded.append((metric_name, float(value), dict(dimension or {})))
        return {
            "id": "metric-1",
            "tenant_id": tenant_id,
            "metric_name": metric_name,
            "value": float(value),
            "dimension": dict(dimension or {}),
            "timestamp": "2026-04-22T01:00:00+00:00",
        }

    def fake_execute(action: str, context: dict, *, db=None):
        return {
            "requested_action": action,
            "mapped_action": "DEEP_ANALYSIS",
            "shadow": {"status": "simulated"},
            "live": {"status": "queued"},
            "status": "shadow",
            "allowed": False,
            "reason": "test double",
        }

    def fake_store(context: dict, action: dict | str, result: dict, embedding: dict, db=None):
        return {"incident_id": str(context.get("incident_id") or "inc-test"), "id": "memory-1"}

    monkeypatch.setattr(pipeline, "record_metric_snapshot", fake_record_metric_snapshot)
    monkeypatch.setattr(pipeline, "execute", fake_execute)
    monkeypatch.setattr(pipeline, "store", fake_store)

    result = pipeline.run_pipeline(
        {
            "incident_id": "inc-phase-2",
            "incident_detail": {"sys_id": "inc-phase-2", "priority": 1},
            "context": {"priority": 1, "chaos_score": 0.84, "pressure": 93, "entropy": 0.61},
            "nodes": [
                {"node_id": "server:db", "kind": "server", "features": {"chaos": 0.9, "pressure": 0.8, "entropy": 0.5, "priority": 1}},
                {"node_id": "application:api", "kind": "application", "features": {"chaos": 0.4, "pressure": 0.5, "entropy": 0.2, "priority": 1}},
            ],
            "edges": [{"source": "server:db", "target": "application:api", "weight": 0.8}],
            "shadow_mode": True,
        },
        db=object(),
    )

    metric_names = {name for name, _value, _dimension in recorded}
    assert "cognitive.pipeline_runs_total" in metric_names
    assert "cognitive.pipeline_latency_seconds" in metric_names
    assert "cognitive.decision_confidence" in metric_names
    assert "cognitive.execution_success" in metric_names
    assert result["feedback"]["status"] == "shadow"
