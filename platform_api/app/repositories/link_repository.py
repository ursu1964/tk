from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event_incident_link import EventIncidentLink
from app.models.event_server_link import EventServerLink
from app.models.incident_server_link import IncidentServerLink
from app.models.server_application_link import ServerApplicationLink


class LinkRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def has_incident_server_link(self, incident_id, server_id) -> bool:
        stmt = select(IncidentServerLink).where(
            IncidentServerLink.incident_id == incident_id,
            IncidentServerLink.server_id == server_id,
        )
        return self.db.execute(stmt).scalar_one_or_none() is not None

    def has_server_application_link(self, server_id, application_id) -> bool:
        stmt = select(ServerApplicationLink).where(
            ServerApplicationLink.server_id == server_id,
            ServerApplicationLink.application_id == application_id,
        )
        return self.db.execute(stmt).scalar_one_or_none() is not None

    def has_event_incident_link(self, event_id, incident_id) -> bool:
        stmt = select(EventIncidentLink).where(
            EventIncidentLink.event_id == event_id,
            EventIncidentLink.incident_id == incident_id,
        )
        return self.db.execute(stmt).scalar_one_or_none() is not None

    def has_event_server_link(self, event_id, server_id) -> bool:
        stmt = select(EventServerLink).where(
            EventServerLink.event_id == event_id,
            EventServerLink.server_id == server_id,
        )
        return self.db.execute(stmt).scalar_one_or_none() is not None
