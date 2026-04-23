from __future__ import annotations

from app.runtime.workers.base_worker import BaseWorker


class DummyWorker(BaseWorker):
    def process(self, job, db):
        return None


def test_worker_anchors_preserve_trace_context():
    worker = DummyWorker(lambda: None, "dev:all")

    anchors = worker._anchors(
        {
            "id": "job-1",
            "payload": {
                "trace_context": {
                    "request_id": "req-123",
                    "correlation_id": "corr-456",
                }
            },
        },
        "job-1",
    )

    assert anchors["request_id"] == "req-123"
    assert anchors["trace_correlation_id"] == "corr-456"
