from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.event_incident_link import EventIncidentLink
from app.models.incident import Incident


class CorrelationLinkerService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def link_events_to_incidents(self) -> dict[str, int]:
        created_links = 0

        events = self.db.execute(select(Event)).scalars().all()

        for event in events:
            candidate_incidents = []

            if event.correlation_id:
                candidate_incidents = self.db.execute(
                    select(Incident).where(Incident.correlation_id == event.correlation_id)
                ).scalars().all()

            if not candidate_incidents and event.cmdb_ci:
                candidate_incidents = self.db.execute(
                    select(Incident).where(Incident.cmdb_ci == event.cmdb_ci)
                ).scalars().all()

            for incident in candidate_incidents:
                existing = self.db.execute(
                    select(EventIncidentLink).where(
                        EventIncidentLink.event_id == event.id,
                        EventIncidentLink.incident_id == incident.sys_id,
                    )
                ).scalar_one_or_none()

                if existing is not None:
                    continue

                self.db.add(
                    EventIncidentLink(
                        event_id=event.id,
                        incident_id=incident.sys_id,
                    )
                )
                created_links += 1

        self.db.commit()
        return {"created_links": created_links}
