from __future__ import annotations

from datetime import datetime, timezone


def derive_sla_status(
    *,
    opened_at,
    sla_due,
    resolved_at,
    closed_at,
    state: str | None,
) -> str:
    if not opened_at or not sla_due:
        return "no_sla"

    completion_time = resolved_at or closed_at
    if completion_time:
        return "completed_in_time" if completion_time <= sla_due else "completed_breached"

    now = datetime.now(timezone.utc)
    if now > sla_due:
        return "breached"

    total_window = (sla_due - opened_at).total_seconds()
    if total_window <= 0:
        return "at_risk"

    elapsed = (now - opened_at).total_seconds()
    if (elapsed / total_window) >= 0.8:
        return "at_risk"

    return "on_track"

