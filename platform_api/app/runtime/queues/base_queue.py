from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.runtime.job_state_machine import (
    JOB_STATUS_PENDING,
    JOB_STATUS_QUEUED,
    transition_job_status,
)


class BaseQueue:
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _trace_context(payload: dict, anchors: dict | None = None) -> dict:
        trace_context = dict((payload or {}).get("trace_context") or {})
        anchors = anchors or {}
        request_id = trace_context.get("request_id") or payload.get("request_id") or anchors.get("request_id")
        correlation_id = trace_context.get("correlation_id") or payload.get("correlation_id") or anchors.get("correlation_id")
        if request_id:
            trace_context["request_id"] = str(request_id)
        if correlation_id:
            trace_context["correlation_id"] = str(correlation_id)
        return trace_context

    def enqueue(
        self,
        job_type: str,
        payload: dict,
        partition_key: str,
        priority: int = 3,
        environment: str = "dev",
        tenant_id: str = "default",
        job_id: uuid.UUID | None = None,
        anchors: dict | None = None,
    ) -> uuid.UUID:
        job_id = job_id or uuid.uuid4()
        self.db.execute(
            text(
                """
                INSERT INTO job_queue (
                    id, tenant_id, job_type, payload, partition_key, priority, status, environment, created_at, retry_count
                )
                VALUES (
                    :id, :tenant_id, :job_type, :payload, :partition_key, :priority, :status, :environment, :created_at, :retry_count
                )
                """
            ),
            {
                "id": job_id,
                "tenant_id": tenant_id,
                "job_type": job_type,
                "payload": json.dumps(payload),
                "partition_key": partition_key,
                "priority": priority,
                "status": JOB_STATUS_PENDING,
                "environment": environment,
                "created_at": datetime.now(timezone.utc),
                "retry_count": 0,
            },
        )
        from app.services.event_store_service import EventStoreService

        EventStoreService(self.db).emit(
            event_type="Queue.Job.Created",
            environment=environment,
            trace_context=self._trace_context(payload, anchors),
            anchors=anchors
            or {
                "job_id": str(job_id),
                "analysis_id": str(job_id),
                "scenario_id": str(job_id),
                "workspace_id": str(job_id),
            },
            status="success",
            metadata={
                "job_type": job_type,
                "partition_key": partition_key,
                "priority": priority,
            },
            data=payload,
            event_id=job_id,
            timestamp=datetime.now(timezone.utc),
        )
        self.db.commit()
        return job_id

    def get_job(self, job_id):
        return self.db.execute(
            text("SELECT * FROM job_queue WHERE id = :job_id"),
            {"job_id": job_id},
        ).mappings().first()


def fetch_next_job(db: Session, partition_key: str):
    if partition_key == "all":
        row = db.execute(
            text(
                """
                WITH next_job AS (
                    SELECT id
                    FROM job_queue
                    WHERE status = 'pending'
                    ORDER BY priority ASC, created_at ASC
                    LIMIT 1
                    FOR UPDATE SKIP LOCKED
                )
                UPDATE job_queue AS jq
                SET status = 'queued',
                    queued_at = NOW()
                FROM next_job
                WHERE jq.id = next_job.id
                RETURNING jq.*
                """
            )
        ).mappings().first()
    else:
        row = db.execute(
            text(
                """
                WITH next_job AS (
                    SELECT id
                    FROM job_queue
                    WHERE status = 'pending'
                      AND partition_key = :partition_key
                    ORDER BY priority ASC, created_at ASC
                    LIMIT 1
                    FOR UPDATE SKIP LOCKED
                )
                UPDATE job_queue AS jq
                SET status = 'queued',
                    queued_at = NOW()
                FROM next_job
                WHERE jq.id = next_job.id
                RETURNING jq.*
                """
            ),
            {"partition_key": partition_key},
        ).mappings().first()
    if row is None:
        return None
    transition_job_status("pending", JOB_STATUS_QUEUED)
    db.commit()
    return row
