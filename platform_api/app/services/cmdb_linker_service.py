from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.event_server_link import EventServerLink
from app.models.incident import Incident
from app.models.incident_server_link import IncidentServerLink
from app.models.server import Server
from app.repositories.link_repository import LinkRepository


class CmdbLinkerService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.link_repo = LinkRepository(db)

    def link_incidents_to_servers(self) -> dict[str, int]:
        created_links = 0

        incidents = self.db.execute(select(Incident)).scalars().all()

        for incident in incidents:
            if not incident.cmdb_ci:
                continue

            server = self.db.execute(
                select(Server).where(Server.hostname == incident.cmdb_ci)
            ).scalar_one_or_none()
            if server is None:
                continue

            if self.link_repo.has_incident_server_link(incident.sys_id, server.id):
                continue

            self.db.add(
                IncidentServerLink(
                    incident_id=incident.sys_id,
                    server_id=server.id,
                )
            )
            created_links += 1

        self.db.commit()
        return {"created_links": created_links}

    def link_events_to_servers(self) -> dict[str, int]:
        created_links = 0

        events = self.db.execute(select(Event)).scalars().all()

        for event in events:
            if not event.cmdb_ci:
                continue

            server = self.db.execute(
                select(Server).where(Server.hostname == event.cmdb_ci)
            ).scalar_one_or_none()
            if server is None:
                continue

            existing = self.db.execute(
                select(EventServerLink).where(
                    EventServerLink.event_id == event.id,
                    EventServerLink.server_id == server.id,
                )
            ).scalar_one_or_none()
            if existing is not None:
                continue

            self.db.add(
                EventServerLink(
                    event_id=event.id,
                    server_id=server.id,
                )
            )
            created_links += 1

        self.db.commit()
        return {"created_links": created_links}
