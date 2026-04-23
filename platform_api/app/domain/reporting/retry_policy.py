from __future__ import annotations

from datetime import datetime, timedelta, timezone


def mark_retry(*, retry_count: int, max_retries: int) -> dict:
    next_retry_count = retry_count + 1

    if next_retry_count >= max_retries:
        return {
            "state": "failed_terminal",
            "retry_count": next_retry_count,
            "next_retry_at": None,
        }

    next_retry_at = datetime.now(timezone.utc) + timedelta(minutes=15 * next_retry_count)

    return {
        "state": "failed_retryable",
        "retry_count": next_retry_count,
        "next_retry_at": next_retry_at,
    }
