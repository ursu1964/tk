from __future__ import annotations


def should_dead_letter(*, state: str) -> bool:
    return state == "failed_terminal"


def build_dead_letter_record(*, job, reason_code: str) -> dict:
    return {
        "outbound_job_id": job.id,
        "snapshot_id": job.snapshot_id,
        "channel_code": job.channel_code,
        "group_code": job.group_code,
        "reason_code": reason_code,
        "error_message": job.last_error,
        "payload": job.payload,
    }
