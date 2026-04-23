from __future__ import annotations


def build_portal_publish_url(*, snapshot_id: str, base_url: str = "http://127.0.0.1:5173") -> str:
    return f"{base_url}/reports/published/{snapshot_id}"
