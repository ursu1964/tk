from __future__ import annotations

from app.models.incident_application_link import IncidentApplicationLink
from app.repositories.base import BaseRepository


class IncidentApplicationLinkRepository(BaseRepository[IncidentApplicationLink]):
    """Repository scaffold for incident-application links."""

    def list_for_incident(self, incident_id: str) -> list[IncidentApplicationLink]:
        raise NotImplementedError
