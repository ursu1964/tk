from __future__ import annotations

import uuid
from typing import Sequence

from sqlalchemy import and_, select
from sqlalchemy.orm import Session, joinedload

from app.models.event_incident_link import EventIncidentLink
from app.models.event import Event


class EventRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_events(self, limit: int = 100, offset: int = 0) -> Sequence[Event]:
        stmt = (
            select(Event)
            .options(joinedload(Event.incident_links))
            .order_by(Event.event_time.desc())
            .offset(offset)
            .limit(limit)
        )
        return self.db.execute(stmt).unique().scalars().all()

    def get_by_id(self, event_id: uuid.UUID) -> Event | None:
        stmt = (
            select(Event)
            .options(joinedload(Event.incident_links))
            .where(Event.id == event_id)
        )
        return self.db.execute(stmt).unique().scalar_one_or_none()

    def get_by_correlation_id(self, correlation_id: str) -> Sequence[Event]:
        stmt = (
            select(Event)
            .where(Event.correlation_id == correlation_id)
            .order_by(Event.event_time.desc())
        )
        return self.db.execute(stmt).scalars().all()

    def list_by_incident(self, incident_id: uuid.UUID) -> list[Event]:
        stmt = (
            select(Event)
            .join(EventIncidentLink, EventIncidentLink.event_id == Event.id)
            .where(EventIncidentLink.incident_id == incident_id)
            .order_by(Event.event_time.desc())
        )
        return list(self.db.execute(stmt).scalars().all())

    def create(self, event: Event) -> Event:
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event

    def get_existing_duplicate(
        self,
        *,
        event_time,
        source: str | None,
        correlation_id: str | None,
        message: str | None,
    ) -> Event | None:
        stmt = select(Event).where(
            and_(
                Event.event_time == event_time,
                Event.source.is_not_distinct_from(source),
                Event.correlation_id.is_not_distinct_from(correlation_id),
                Event.message.is_not_distinct_from(message),
            )
        )
        return self.db.execute(stmt).scalar_one_or_none()
