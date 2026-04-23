from __future__ import annotations

from app.marl.testing.event_validator import validate_marl_event
from app.marl.testing.payload_generator import build_marl_event_payload, build_marl_job_payload


def test_build_marl_job_payload_uses_authoritative_contract():
    payload = build_marl_job_payload(
        job_type="marl_train",
        environment="local",
        partition_key="local:marl:P2",
        anchors={"analysis_id": "analysis-1", "scenario_id": "scenario-2", "workspace_id": "ws-3"},
        input_payload={"ticket_ids": ["t1", "t2"], "payload": {"episodes": 10}},
        metadata={"requested_by": "tester", "priority": 2},
    )

    assert payload["job_type"] == "marl_train"
    assert payload["anchors"]["analysis_id"] == "analysis-1"
    assert payload["input"]["ticket_ids"] == ["t1", "t2"]
    assert payload["metadata"]["priority"] == 2


def test_validate_marl_event_accepts_strict_event_payload():
    event = build_marl_event_payload(
        event_type="MARL.Recommendation.Created",
        job_id="job-1",
        anchors={"analysis_id": "analysis-1"},
        data={"summary": {"count": 2}},
    )

    assert validate_marl_event(event) == []


def test_validate_marl_event_rejects_bad_shape():
    errors = validate_marl_event(
        {
            "event_type": "bad_event_name",
            "timestamp": "2026-04-21T00:00:00Z",
            "anchors": {},
            "status": "unknown",
            "data": {},
        }
    )

    assert any("invalid event_type" in item for item in errors)
    assert any("missing required anchor 'job_id'" in item for item in errors)
    assert any("invalid status" in item for item in errors)


def test_validate_marl_event_requires_all_traceability_anchors():
    event = build_marl_event_payload(
        event_type="MARL.Recommendation.Created",
        job_id="job-1",
        anchors={"analysis_id": "analysis-1", "scenario_id": "scenario-2"},
        data={"summary": {"count": 2}},
    )
    event["anchors"].pop("workspace_id", None)

    errors = validate_marl_event(event)

    assert any("missing required anchor 'workspace_id'" in item for item in errors)
