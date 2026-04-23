from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from app.marl.contracts.marl_job import JOB_TYPES


def build_marl_job_payload(
    *,
    job_type: str,
    environment: str = "dev",
    partition_key: str,
    anchors: dict[str, Any] | None = None,
    input_payload: dict[str, Any] | None = None,
    metadata: dict[str, Any] | None = None,
    job_id: UUID | None = None,
) -> dict[str, Any]:
    if job_type not in JOB_TYPES:
        raise ValueError(f"Unsupported MARL job_type={job_type}")

    job_uuid = job_id or uuid4()
    anchors = dict(anchors or {})
    input_payload = dict(input_payload or {})
    metadata = dict(metadata or {})
    return {
        "job_id": str(job_uuid),
        "job_type": job_type,
        "environment": environment,
        "partition_key": partition_key,
        "anchors": {
            "analysis_id": _stringify_uuid(anchors.get("analysis_id") or job_uuid),
            "scenario_id": _stringify_uuid(anchors.get("scenario_id") or job_uuid),
            "workspace_id": _stringify_uuid(anchors.get("workspace_id") or job_uuid),
            "job_id": _stringify_uuid(anchors.get("job_id") or job_uuid),
        },
        "input": {
            "ticket_ids": [str(item) for item in input_payload.get("ticket_ids", [])],
            "time_range": input_payload.get("time_range"),
            "payload": input_payload.get("payload", {}),
        },
        "metadata": {
            "requested_by": metadata.get("requested_by"),
            "priority": int(metadata.get("priority", 3)),
        },
    }


def build_marl_event_payload(
    *,
    event_type: str,
    job_id: UUID | str,
    anchors: dict[str, Any] | None = None,
    status: str = "success",
    data: dict[str, Any] | None = None,
    event_id: UUID | None = None,
) -> dict[str, Any]:
    return {
        "event_id": str(event_id or uuid4()),
        "event_type": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "anchors": {
            "analysis_id": _stringify_uuid((anchors or {}).get("analysis_id") or job_id),
            "scenario_id": _stringify_uuid((anchors or {}).get("scenario_id") or job_id),
            "workspace_id": _stringify_uuid((anchors or {}).get("workspace_id") or job_id),
            "job_id": str(job_id),
        },
        "status": status,
        "data": data or {},
    }


def _stringify_uuid(value: Any) -> str | None:
    if value is None or value == "":
        return None
    return str(value)
