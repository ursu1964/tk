from __future__ import annotations

from datetime import datetime, timedelta, timezone

WINDOW_PRESETS: dict[str, timedelta] = {
    "24h": timedelta(days=1),
    "7d": timedelta(days=7),
    "30d": timedelta(days=30),
    "90d": timedelta(days=90),
}


def _parse_datetime(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def resolve_time_window(
    preset: str | None,
    start_at: str | None,
    end_at: str | None,
) -> tuple[datetime, datetime, str]:
    now = datetime.now(timezone.utc)

    if start_at and end_at:
        return _parse_datetime(start_at), _parse_datetime(end_at), preset or "custom"

    resolved_preset = preset or "7d"
    duration = WINDOW_PRESETS.get(resolved_preset, WINDOW_PRESETS["7d"])
    end = _parse_datetime(end_at) if end_at else now
    start = _parse_datetime(start_at) if start_at else end - duration
    return start, end, resolved_preset
