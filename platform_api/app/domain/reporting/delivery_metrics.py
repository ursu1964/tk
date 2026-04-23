from __future__ import annotations


def build_delivery_metrics(*, jobs: list, executions: list) -> dict:
    queued_jobs = sum(1 for item in jobs if item.state == "queued")
    delivered_jobs = sum(1 for item in jobs if item.state == "delivered")
    failed_jobs = sum(1 for item in jobs if "failed" in item.state)
    retryable_jobs = sum(1 for item in jobs if item.state == "failed_retryable")
    terminal_failures = sum(1 for item in jobs if item.state == "failed_terminal")

    durations = [item.duration_ms for item in executions if item.duration_ms is not None]
    average_duration_ms = (sum(durations) / len(durations)) if durations else 0.0

    return {
        "queued_jobs": queued_jobs,
        "delivered_jobs": delivered_jobs,
        "failed_jobs": failed_jobs,
        "retryable_jobs": retryable_jobs,
        "terminal_failures": terminal_failures,
        "average_duration_ms": round(average_duration_ms, 2),
    }
