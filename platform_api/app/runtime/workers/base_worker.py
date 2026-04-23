from __future__ import annotations

import time
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import text

from app.runtime.queues.base_queue import fetch_next_job
from app.runtime.job_state_machine import (
    JOB_STATUS_COMPLETED,
    JOB_STATUS_FAILED,
    JOB_STATUS_QUEUED,
    JOB_STATUS_RUNNING,
    transition_job_status,
)


class BaseWorker:
    def __init__(self, db_factory, partition_key: str):
        self.db_factory = db_factory
        self.partition_key = partition_key

    @staticmethod
    def _trace_context(job: dict) -> dict:
        payload = job.get("payload") or {}
        trace_context = dict(payload.get("trace_context") or {})
        request_id = trace_context.get("request_id") or payload.get("request_id")
        correlation_id = trace_context.get("correlation_id") or payload.get("correlation_id")
        if request_id:
            trace_context["request_id"] = str(request_id)
        if correlation_id:
            trace_context["correlation_id"] = str(correlation_id)
        return trace_context

    def run(self):
        while True:
            db = self.db_factory()
            try:
                job = fetch_next_job(db, self.partition_key)
                if not job:
                    time.sleep(1)
                    continue

                try:
                    current_status = job["status"]
                    self.mark_started(db, job, current_status)
                    current_status = JOB_STATUS_RUNNING
                    self.process(job, db)
                    self.mark_done(db, job, current_status)
                except Exception as exc:
                    self.fail_job(db, job, current_status, str(exc))
            finally:
                db.close()

    def _anchors(self, job: dict, job_id) -> dict:
        payload = job.get("payload") or {}
        anchors = dict(payload.get("anchors") or {})
        trace_context = self._trace_context(job)
        anchors.setdefault("job_id", str(job_id))
        anchors.setdefault("analysis_id", str(anchors.get("analysis_id") or job_id))
        anchors.setdefault("scenario_id", str(anchors.get("scenario_id") or job_id))
        anchors.setdefault("workspace_id", str(anchors.get("workspace_id") or job_id))
        incident_id = payload.get("incident_id") or anchors.get("incident_id")
        if incident_id:
            anchors.setdefault("incident_id", str(incident_id))
        correlation_id = payload.get("correlation_id") or anchors.get("correlation_id")
        if correlation_id:
            anchors.setdefault("correlation_id", str(correlation_id))
        request_id = trace_context.get("request_id") or payload.get("request_id")
        if request_id:
            anchors.setdefault("request_id", str(request_id))
        if trace_context.get("correlation_id"):
            anchors.setdefault("trace_correlation_id", str(trace_context["correlation_id"]))
        return anchors

    def mark_started(self, db, job, current_status):
        job_id = job["id"]
        transition_job_status(current_status, JOB_STATUS_RUNNING)
        environment = job.get("environment") or (self.partition_key.split(":")[0] if ":" in self.partition_key else "dev")
        result = db.execute(
            text(
                "UPDATE job_queue SET status = 'running', started_at = NOW() WHERE id = :job_id AND status = 'queued'"
            ),
            {"job_id": job_id},
        )
        if result.rowcount != 1:
            raise ValueError(f"Unable to mark job {job_id} as running")
        db.commit()
        from app.services.event_store_service import EventStoreService

        EventStoreService(db).emit(
            event_type="Worker.Started",
            environment=environment,
            trace_context=self._trace_context(job),
            anchors=self._anchors(job, job_id),
            status="running",
            metadata={"job_id": str(job_id)},
            data={"phase": "started"},
            event_id=uuid4(),
            timestamp=datetime.now(timezone.utc),
        )

    def mark_done(self, db, job, current_status):
        job_id = job["id"]
        transition_job_status(current_status, JOB_STATUS_COMPLETED)
        environment = job.get("environment") or (self.partition_key.split(":")[0] if ":" in self.partition_key else "dev")
        result = db.execute(
            text(
                "UPDATE job_queue SET status = 'completed', finished_at = NOW() WHERE id = :job_id AND status = 'running'"
            ),
            {"job_id": job_id},
        )
        if result.rowcount != 1:
            raise ValueError(f"Unable to mark job {job_id} as completed")
        db.commit()
        from app.services.event_store_service import EventStoreService

        EventStoreService(db).emit(
            event_type="Worker.Execution.Completed",
            environment=environment,
            trace_context=self._trace_context(job),
            anchors=self._anchors(job, job_id),
            status="success",
            metadata={"job_id": str(job_id)},
            data={"phase": "completed"},
            event_id=uuid4(),
            timestamp=datetime.now(timezone.utc),
        )
        EventStoreService(db).emit(
            event_type="Queue.Job.Completed",
            environment=environment,
            trace_context=self._trace_context(job),
            anchors=self._anchors(job, job_id),
            status="success",
            metadata={"job_id": str(job_id)},
            data={"state": "completed"},
            event_id=uuid4(),
            timestamp=datetime.now(timezone.utc),
        )

    def fail_job(self, db, job, current_status, error_message: str):
        job_id = job["id"]
        if current_status not in {JOB_STATUS_QUEUED, JOB_STATUS_RUNNING}:
            current_status = JOB_STATUS_RUNNING
        transition_job_status(current_status, JOB_STATUS_FAILED)
        environment = job.get("environment") or (self.partition_key.split(":")[0] if ":" in self.partition_key else "dev")
        result = db.execute(
            text(
                "UPDATE job_queue SET status = 'failed', finished_at = NOW(), error_message = :error_message, retry_count = retry_count + 1 WHERE id = :job_id"
            ),
            {"job_id": job_id, "error_message": error_message},
        )
        if result.rowcount != 1:
            raise ValueError(f"Unable to mark job {job_id} as failed")
        db.commit()
        from app.services.event_store_service import EventStoreService

        EventStoreService(db).emit(
            event_type="Worker.Execution.Failed",
            environment=environment,
            trace_context=self._trace_context(job),
            anchors=self._anchors(job, job_id),
            status="failed",
            metadata={"job_id": str(job_id)},
            data={"error_message": error_message},
            event_id=uuid4(),
            timestamp=datetime.now(timezone.utc),
        )
        EventStoreService(db).emit(
            event_type="Queue.Job.Failed",
            environment=environment,
            trace_context=self._trace_context(job),
            anchors=self._anchors(job, job_id),
            status="failed",
            metadata={"job_id": str(job_id)},
            data={"error_message": error_message},
            event_id=uuid4(),
            timestamp=datetime.now(timezone.utc),
        )

    def process(self, job, db):
        raise NotImplementedError
