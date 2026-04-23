from __future__ import annotations

JOB_STATUS_PENDING = "pending"
JOB_STATUS_QUEUED = "queued"
JOB_STATUS_RUNNING = "running"
JOB_STATUS_COMPLETED = "completed"
JOB_STATUS_FAILED = "failed"
JOB_STATUS_DEAD_LETTER = "dead_letter"

JOB_STATUSES = (
    JOB_STATUS_PENDING,
    JOB_STATUS_QUEUED,
    JOB_STATUS_RUNNING,
    JOB_STATUS_COMPLETED,
    JOB_STATUS_FAILED,
    JOB_STATUS_DEAD_LETTER,
)

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    JOB_STATUS_PENDING: {JOB_STATUS_QUEUED},
    JOB_STATUS_QUEUED: {JOB_STATUS_RUNNING, JOB_STATUS_FAILED, JOB_STATUS_DEAD_LETTER},
    JOB_STATUS_RUNNING: {JOB_STATUS_COMPLETED, JOB_STATUS_FAILED, JOB_STATUS_DEAD_LETTER},
    JOB_STATUS_FAILED: {JOB_STATUS_QUEUED, JOB_STATUS_DEAD_LETTER},
    JOB_STATUS_COMPLETED: set(),
    JOB_STATUS_DEAD_LETTER: set(),
}


def normalize_job_status(status: str) -> str:
    normalized = status.strip().lower()
    if normalized not in JOB_STATUSES:
        raise ValueError(f"Unsupported job status: {status}")
    return normalized


def transition_job_status(current_status: str, next_status: str) -> str:
    current = normalize_job_status(current_status)
    target = normalize_job_status(next_status)
    if target not in ALLOWED_TRANSITIONS[current]:
        raise ValueError(f"Invalid job status transition: {current} -> {target}")
    return target


def is_terminal_job_status(status: str) -> bool:
    normalized = normalize_job_status(status)
    return normalized in {JOB_STATUS_COMPLETED, JOB_STATUS_FAILED, JOB_STATUS_DEAD_LETTER}
