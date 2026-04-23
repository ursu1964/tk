from __future__ import annotations

from collections.abc import Sequence
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event_stream import EventStream


class EventStreamRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def append(self, event: EventStream) -> EventStream:
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event

    def list_events(
        self,
        *,
        limit: int = 100,
        offset: int = 0,
        event_type: str | None = None,
    ) -> Sequence[EventStream]:
        stmt = select(EventStream).order_by(EventStream.timestamp.desc()).offset(offset).limit(limit)
        if event_type:
            stmt = stmt.where(EventStream.event_type == event_type)
        return self.db.execute(stmt).scalars().all()

    def get_by_event_id(self, event_id: UUID) -> EventStream | None:
        stmt = select(EventStream).where(EventStream.event_id == event_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def list_by_anchor(self, anchor_name: str, anchor_value: str) -> list[EventStream]:
        stmt = select(EventStream).where(EventStream.anchors[anchor_name].astext == anchor_value)
        return list(self.db.execute(stmt).scalars().all())

    def get_event_payloads(self, *, limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
        rows = self.list_events(limit=limit, offset=offset)
        return [
            {
                "id": str(row.id),
                "event_id": str(row.event_id),
                "event_type": row.event_type,
                "timestamp": row.timestamp.isoformat(),
                "environment": row.environment,
                "anchors": row.anchors,
                "status": row.status,
                "metadata": row.event_metadata,
                "data": row.data,
                "created_at": row.created_at.isoformat(),
            }
            for row in rows
        ]
