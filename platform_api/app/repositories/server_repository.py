from __future__ import annotations

import uuid
from typing import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.application import Application
from app.models.incident import Incident
from app.models.incident_server_link import IncidentServerLink
from app.models.server import Server
from app.models.server_application_link import ServerApplicationLink


class ServerRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_servers(self, limit: int = 100, offset: int = 0) -> Sequence[Server]:
        stmt = (
            select(Server)
            .options(
                joinedload(Server.incident_links),
                joinedload(Server.application_links),
            )
            .order_by(Server.hostname.asc())
            .offset(offset)
            .limit(limit)
        )
        return self.db.execute(stmt).unique().scalars().all()

    def get_by_id(self, server_id: uuid.UUID) -> Server | None:
        stmt = (
            select(Server)
            .options(
                joinedload(Server.incident_links),
                joinedload(Server.application_links),
            )
            .where(Server.id == server_id)
        )
        return self.db.execute(stmt).unique().scalar_one_or_none()

    def get_by_hostname(self, hostname: str) -> Server | None:
        stmt = select(Server).where(Server.hostname == hostname)
        return self.db.execute(stmt).scalar_one_or_none()

    def create(self, server: Server) -> Server:
        self.db.add(server)
        self.db.commit()
        self.db.refresh(server)
        return server

    def get_server_detail_stats(self, server_id: uuid.UUID) -> dict[str, int]:
        incident_count_stmt = (
            select(func.count(IncidentServerLink.id))
            .where(IncidentServerLink.server_id == server_id)
        )
        application_count_stmt = (
            select(func.count(ServerApplicationLink.id))
            .where(ServerApplicationLink.server_id == server_id)
        )

        incident_count = int(self.db.execute(incident_count_stmt).scalar() or 0)
        application_count = int(self.db.execute(application_count_stmt).scalar() or 0)

        return {
            "incident_count": incident_count,
            "application_count": application_count,
        }

    def get_related_applications(self, server_id: uuid.UUID):
        stmt = (
            select(Application)
            .join(ServerApplicationLink, ServerApplicationLink.application_id == Application.id)
            .where(ServerApplicationLink.server_id == server_id)
            .order_by(Application.name.asc())
        )
        return self.db.execute(stmt).scalars().all()

    def get_related_incidents(self, server_id: uuid.UUID):
        stmt = (
            select(Incident)
            .join(IncidentServerLink, IncidentServerLink.incident_id == Incident.sys_id)
            .where(IncidentServerLink.server_id == server_id)
            .order_by(Incident.opened_at.desc(), Incident.number.asc())
        )
        return self.db.execute(stmt).scalars().all()

    def list_related_incidents(self, server_id: uuid.UUID):
        return self.get_related_incidents(server_id)
