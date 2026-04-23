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


def normalize_application_record(record: dict[str, str]) -> dict:
    tier = (_clean(record.get("tier")) or "").lower() or None

    return {
        "name": _clean(record.get("name")),
        "tier": tier,
        "owner": _clean(record.get("owner")),
        "created_at": _to_datetime(record.get("created_at")),
    }
