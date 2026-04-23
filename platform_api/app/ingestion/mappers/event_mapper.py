from __future__ import annotations

from app.models.event import Event


def map_event_record_to_model(data: dict) -> Event:
    return Event(
        event_time=data.get("event_time"),
        source=data.get("source"),
        severity=data.get("severity"),
        message=data.get("message"),
        correlation_id=data.get("correlation_id"),
        cmdb_ci=data.get("cmdb_ci"),
    )
