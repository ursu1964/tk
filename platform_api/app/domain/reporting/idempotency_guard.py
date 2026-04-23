from __future__ import annotations

import hashlib


def build_idempotency_key(*, outbound_job_id: str, channel_code: str, group_code: str | None) -> str:
    raw = f"{outbound_job_id}:{channel_code}:{group_code or 'none'}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
