from __future__ import annotations

from app.models.event_incident_link import EventIncidentLink
from app.repositories.base import BaseRepository


class EventIncidentLinkRepository(BaseRepository[EventIncidentLink]):
    """Repository scaffold for event-incident links."""

    def list_for_event(self, event_id: str) -> list[EventIncidentLink]:
        raise NotImplementedError
