from __future__ import annotations

from datetime import datetime


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped if stripped else None


def _to_datetime(value: str | None) -> datetime | None:
    cleaned = _clean(value)
    if cleaned is None:
        return None
    return datetime.fromisoformat(cleaned)


def normalize_event_record(record: dict[str, str]) -> dict:
    severity = (_clean(record.get("severity")) or "").lower() or None
    return {
        "event_time": _to_datetime(record.get("event_time")),
        "source": _clean(record.get("source")),
        "severity": severity,
        "message": _clean(record.get("message")),
        "correlation_id": _clean(record.get("correlation_id")),
        "cmdb_ci": _clean(record.get("cmdb_ci")),
    }
