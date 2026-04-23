from __future__ import annotations

from app.models.incident_server_link import IncidentServerLink
from app.repositories.base import BaseRepository


class IncidentServerLinkRepository(BaseRepository[IncidentServerLink]):
    """Repository scaffold for incident-server links."""

    def list_for_incident(self, incident_id: str) -> list[IncidentServerLink]:
        raise NotImplementedError
