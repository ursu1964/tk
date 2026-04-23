from __future__ import annotations

from uuid import UUID

from app.runtime.partitioning.partition_strategy import build_partition
from app.runtime.queues.base_queue import BaseQueue


def enqueue_incident_job(
    db,
    *,
    incident_id: str,
    tenant_id: str = "default",
    environment: str = "dev",
    priority: int = 3,
    context: dict | None = None,
    trace_context: dict | None = None,
    request_id: str | None = None,
    correlation_id: str | None = None,
) -> UUID:
    queue = BaseQueue(db)
    job_id = queue.enqueue(
        job_type="incident_analysis",
        payload={
            "incident_id": incident_id,
            "context": context or {},
            "trace_context": trace_context or {},
            "request_id": request_id,
            "correlation_id": correlation_id,
        },
        partition_key=build_partition(environment, "incident", priority),
        priority=priority,
        environment=environment,
        tenant_id=tenant_id,
        anchors={"incident_id": incident_id},
    )
    return job_id
