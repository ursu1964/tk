from __future__ import annotations

from datetime import datetime


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.strip()
    return value if value else None


def _to_datetime(value: str | None) -> datetime | None:
    cleaned = _clean(value)
    if cleaned is None:
        return None
    return datetime.fromisoformat(cleaned)


def normalize_server_record(record: dict[str, str]) -> dict:
    env = (_clean(record.get("environment")) or "").lower() or None

    return {
        "hostname": _clean(record.get("hostname")),
        "ip_address": _clean(record.get("ip_address")),
        "environment": env,
        "created_at": _to_datetime(record.get("created_at")),
        "application_names": [
            item.strip() for item in (record.get("application_names") or "").split("|") if item.strip()
        ],
    }
