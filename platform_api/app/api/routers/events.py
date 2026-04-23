from __future__ import annotations

from datetime import timezone
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.events.catalog import EventEnvelope
from app.services.event_store_service import EventStoreService

router = APIRouter(prefix="/events", tags=["events"])


@router.get("/catalog")
def get_event_catalog(scope: str = Query(default="full")) -> dict[str, list[str]]:
    return EventStoreService.catalog(scope=scope)


@router.get("/stream")
def list_event_stream(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    event_type: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    service = EventStoreService(db)
    return service.list_stream(limit=limit, offset=offset, event_type=event_type)


@router.post("/emit")
def emit_event(envelope: EventEnvelope, db: Session = Depends(get_db)) -> dict[str, Any]:
    service = EventStoreService(db)
    return service.emit(
        event_type=envelope.event_type,
        environment=envelope.environment,
        anchors=envelope.anchors.model_dump(),
        status=envelope.status,
        metadata=envelope.metadata,
        data=envelope.data,
        event_id=envelope.event_id,
        timestamp=envelope.timestamp.astimezone(timezone.utc) if envelope.timestamp.tzinfo else envelope.timestamp.replace(tzinfo=timezone.utc),
    )
