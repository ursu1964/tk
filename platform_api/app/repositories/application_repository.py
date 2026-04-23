from __future__ import annotations

import uuid
from typing import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.application import Application
from app.models.incident import Incident
from app.models.incident_application_link import IncidentApplicationLink
from app.models.server import Server
from app.models.server_application_link import ServerApplicationLink


class ApplicationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_applications(self, limit: int = 100, offset: int = 0) -> Sequence[Application]:
        stmt = (
            select(Application)
            .options(joinedload(Application.server_links), joinedload(Application.incident_links))
            .order_by(Application.name.asc())
            .offset(offset)
            .limit(limit)
        )
        return self.db.execute(stmt).unique().scalars().all()

    def get_by_id(self, application_id: uuid.UUID) -> Application | None:
        stmt = (
            select(Application)
            .options(
                joinedload(Application.server_links),
                joinedload(Application.incident_links),
            )
            .where(Application.id == application_id)
        )
        return self.db.execute(stmt).unique().scalar_one_or_none()

    def get_by_name(self, name: str) -> Application | None:
        stmt = select(Application).where(Application.name == name)
        return self.db.execute(stmt).scalar_one_or_none()

    def create(self, application: Application) -> Application:
        self.db.add(application)
        self.db.commit()
        self.db.refresh(application)
        return application

    def get_application_detail_stats(self, application_id: uuid.UUID) -> dict[str, int]:
        server_count_stmt = (
            select(func.count(ServerApplicationLink.id))
            .where(ServerApplicationLink.application_id == application_id)
        )
        incident_count_stmt = (
            select(func.count(IncidentApplicationLink.id))
            .where(IncidentApplicationLink.application_id == application_id)
        )

        server_count = int(self.db.execute(server_count_stmt).scalar() or 0)
        incident_count = int(self.db.execute(incident_count_stmt).scalar() or 0)

        return {
            "server_count": server_count,
            "incident_count": incident_count,
        }

    def get_related_servers(self, application_id: uuid.UUID):
        stmt = (
            select(Server)
            .join(ServerApplicationLink, ServerApplicationLink.server_id == Server.id)
            .where(ServerApplicationLink.application_id == application_id)
            .order_by(Server.hostname.asc())
        )
        return self.db.execute(stmt).scalars().all()

    def get_related_incidents(self, application_id: uuid.UUID):
        stmt = (
            select(Incident)
            .join(IncidentApplicationLink, IncidentApplicationLink.incident_id == Incident.sys_id)
            .where(IncidentApplicationLink.application_id == application_id)
            .order_by(Incident.opened_at.desc(), Incident.number.asc())
        )
        return self.db.execute(stmt).scalars().all()

    def list_related_incidents(self, application_id: uuid.UUID):
        return self.get_related_incidents(application_id)
