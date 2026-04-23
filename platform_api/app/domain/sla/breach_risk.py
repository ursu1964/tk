from __future__ import annotations

from datetime import datetime, timezone


PRIORITY_WEIGHTS = {
    1: 1.0,
    2: 0.9,
    3: 0.75,
    4: 0.55,
    5: 0.35,
}


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def calculate_breach_risk(
    *,
    opened_at,
    sla_due,
    priority: int | None,
) -> float:
    if not opened_at or not sla_due:
        return 0.0

    total_window = (sla_due - opened_at).total_seconds()
    if total_window <= 0:
        return 1.0

    now = datetime.now(timezone.utc)
    elapsed = (now - opened_at).total_seconds()
    elapsed_ratio = clamp(elapsed / total_window)
    weight = PRIORITY_WEIGHTS.get(priority or 5, 0.35)
    return round(clamp(elapsed_ratio * weight), 4)

