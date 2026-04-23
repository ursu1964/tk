from __future__ import annotations

from math import exp


def time_proximity_score(event_time, opened_at) -> float:
    if not event_time or not opened_at:
        return 0.0

    diff_seconds = abs((opened_at - event_time).total_seconds())
    hours = diff_seconds / 3600.0
    return max(0.0, min(1.0, exp(-hours / 6.0)))


def calculate_correlation_confidence(*, incident, event) -> float:
    correlation_id_match = 1.0 if incident.correlation_id and event.correlation_id and incident.correlation_id == event.correlation_id else 0.0
    alert_id_match = 1.0 if getattr(incident, "u_alert_id", None) and getattr(event, "correlation_id", None) and incident.u_alert_id == event.correlation_id else 0.0
    cmdb_ci_match = 1.0 if getattr(incident, "cmdb_ci", None) and getattr(event, "cmdb_ci", None) and incident.cmdb_ci == event.cmdb_ci else 0.0
    source_match = 1.0 if getattr(incident, "u_source_system", None) and getattr(event, "source", None) and incident.u_source_system == event.source else 0.0
    time_score = time_proximity_score(getattr(event, "event_time", None), getattr(incident, "opened_at", None))

    score = (
        0.35 * correlation_id_match
        + 0.20 * alert_id_match
        + 0.20 * cmdb_ci_match
        + 0.15 * time_score
        + 0.10 * source_match
    )
    return round(max(0.0, min(1.0, score)), 4)

