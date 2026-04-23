from __future__ import annotations

from app.services.event_store_service import EventStoreService


def test_event_store_merges_trace_context_into_payloads():
    metadata, data = EventStoreService._merge_trace_context(
        metadata={"job_type": "analysis"},
        data={"summary": "created"},
        trace_context={"request_id": "req-1", "correlation_id": "corr-2"},
    )

    assert metadata["trace_context"]["request_id"] == "req-1"
    assert data["trace_context"]["correlation_id"] == "corr-2"
    assert metadata["job_type"] == "analysis"
    assert data["summary"] == "created"
