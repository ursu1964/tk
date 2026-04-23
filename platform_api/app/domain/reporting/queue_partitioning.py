from __future__ import annotations

from hashlib import sha256


CHANNEL_PARTITIONS = {
    "email_digest": "email",
    "ops_review_queue": "email",
    "management_briefing": "briefing",
    "internal_portal": "portal",
    "export_package": "export",
}


def build_partition_key(*, channel_code: str, priority: int = 0) -> str:
    channel_bucket = CHANNEL_PARTITIONS.get(channel_code, "general")
    priority_bucket = "high" if priority >= 5 else "normal"
    return f"{channel_bucket}:{priority_bucket}"


def is_partition_match(*, job_partition: str, worker_partition: str) -> bool:
    if worker_partition in {"", "all"}:
        return True
    return job_partition == worker_partition


def shard_index(*, job_id: str, shard_count: int) -> int:
    if shard_count <= 1:
        return 0
    digest = sha256(job_id.encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % shard_count
