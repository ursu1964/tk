from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4


def emit_runtime_event(
    db,
    *,
    event_type: str,
    environment: str = "dev",
    anchors: dict[str, Any] | None = None,
    status: str = "success",
    metadata: dict[str, Any] | None = None,
    data: dict[str, Any] | None = None,
    trace_context: dict[str, Any] | None = None,
    event_id: UUID | None = None,
    timestamp: datetime | None = None,
) -> dict[str, Any]:
    from app.services.event_store_service import EventStoreService

    return EventStoreService(db).emit(
        event_type=event_type,
        environment=environment,
        anchors=anchors,
        status=status,
        metadata=metadata,
        data=data,
        trace_context=trace_context,
        event_id=event_id or uuid4(),
        timestamp=timestamp or datetime.now(timezone.utc),
    )
