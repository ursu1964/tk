from __future__ import annotations

import pytest

from app.events.catalog import EventEnvelope, validate_event_type
from app.services.event_store_service import EventStoreService


def test_event_catalog_includes_core_sre_events():
    catalog = EventStoreService.catalog()

    assert "command" in catalog
    assert "job_lifecycle" in catalog
    assert "worker" in catalog
    assert "ui" in catalog
    assert "Command.Analysis.Run.Requested" in catalog["command"]
    assert "Queue.Job.Created" in catalog["audit_system"]
    assert "MARL.Shadow.Completed" in catalog["marl_advisory"]


def test_validate_event_type_accepts_known_event():
    validate_event_type("Queue.Job.Created")


def test_validate_event_type_rejects_unknown_event():
    with pytest.raises(ValueError):
        validate_event_type("bad.event.name")


def test_event_envelope_normalizes_status_and_anchors():
    envelope = EventEnvelope(
        event_type="Queue.Job.Created",
        environment="local",
        anchors={"job_id": "job-1"},
        status="success",
        metadata={"source": "api"},
        data={"payload": {}},
    )

    assert envelope.event_type == "Queue.Job.Created"
    assert envelope.anchors.job_id == "job-1"
