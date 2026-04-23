from __future__ import annotations

from uuid import UUID

from app.runtime.ingestion import enqueue_incident_job
from app.runtime.execution.pipeline_runner import run_pipeline_for_job


class _DummyDB:
    def close(self) -> None:
        return None


def test_incident_ingest_queues_runtime_job(monkeypatch) -> None:
    captured: dict[str, object] = {}

    def fake_enqueue(self, **kwargs):
        captured.update(kwargs)
        return UUID("00000000-0000-0000-0000-000000000111")

    monkeypatch.setattr("app.runtime.ingestion.BaseQueue.enqueue", fake_enqueue)

    job_id = enqueue_incident_job(
        _DummyDB(),
        incident_id="inc-1",
        tenant_id="tenant-a",
        environment="dev",
        priority=2,
        context={"incident_id": "inc-1", "priority": 2},
        trace_context={"request_id": "req-1", "correlation_id": "corr-1"},
        request_id="req-1",
        correlation_id="corr-1",
    )

    assert job_id == UUID("00000000-0000-0000-0000-000000000111")
    assert captured["job_type"] == "incident_analysis"
    assert captured["partition_key"] == "dev:incident:P2"
    assert captured["anchors"] == {"incident_id": "inc-1"}


def test_runtime_pipeline_emits_events_for_analysis_and_autonomy(monkeypatch) -> None:
    emitted: list[str] = []

    def fake_emit_runtime_event(db, **payload):
        emitted.append(payload["event_type"])
        return {"id": "event-1", "event_type": payload["event_type"]}

    monkeypatch.setattr("app.runtime.execution.pipeline_runner.emit_runtime_event", fake_emit_runtime_event)
    monkeypatch.setattr("app.runtime.execution.pipeline_runner.run_pipeline", lambda context, db=None: {"feedback": {"status": "shadow"}})
    monkeypatch.setattr(
        "app.runtime.execution.pipeline_runner.execute_action",
        lambda action, context, db=None: {"success": True, "action": action, "status": "executed"},
    )

    analysis_result = run_pipeline_for_job(
        _DummyDB(),
        {
            "id": "job-1",
            "job_type": "incident_analysis",
            "environment": "dev",
            "partition_key": "dev:incident:P2",
            "payload": {
                "incident_id": "inc-1",
                "context": {"incident_id": "inc-1", "priority": 1},
                "trace_context": {"request_id": "req-1", "correlation_id": "corr-1"},
                "anchors": {"incident_id": "inc-1"},
            },
        },
    )

    autonomy_result = run_pipeline_for_job(
        _DummyDB(),
        {
                "id": "job-2",
                "job_type": "autonomy_action",
                "environment": "prod",
                "partition_key": "prod:incident:P1",
                "payload": {
                    "incident_id": "inc-2",
                    "action": "SCALE_ANALYTICS_WORKERS",
                    "context": {"incident_id": "inc-2", "environment": "prod", "priority": 1},
                    "trace_context": {"request_id": "req-2", "correlation_id": "corr-2"},
                    "anchors": {"incident_id": "inc-2"},
                },
            },
    )

    assert analysis_result["status"] == "completed"
    assert autonomy_result["status"] in {"pending_approval", "executed", "blocked"}
    assert "Analysis.Job.Started" in emitted
    assert "Analysis.Job.Completed.Success" in emitted
    assert "ActionPendingApproval" in emitted
