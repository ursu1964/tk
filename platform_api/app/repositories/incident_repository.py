from __future__ import annotations

import uuid
from typing import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.incident import Incident


class IncidentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_incidents(self, limit: int = 100, offset: int = 0, tenant_id: str | None = None) -> Sequence[Incident]:
        stmt = select(Incident).options(
            selectinload(Incident.server_links),
            selectinload(Incident.application_links),
            selectinload(Incident.event_links),
        )
        if tenant_id:
            stmt = stmt.where(Incident.tenant_id == tenant_id)
        stmt = (
            stmt
            .order_by(func.coalesce(Incident.opened_at, Incident.sys_created_on).desc(), Incident.number.asc())
            .offset(offset)
            .limit(limit)
        )
        return self.db.execute(stmt).unique().scalars().all()

    def get_by_sys_id(self, sys_id: uuid.UUID, tenant_id: str | None = None) -> Incident | None:
        stmt = (
            select(Incident)
            .options(
                selectinload(Incident.server_links),
                selectinload(Incident.application_links),
                selectinload(Incident.event_links),
            )
            .where(Incident.sys_id == sys_id)
        )
        if tenant_id:
            stmt = stmt.where(Incident.tenant_id == tenant_id)
        return self.db.execute(stmt).unique().scalar_one_or_none()

    def get_by_number(self, number: str, tenant_id: str | None = None) -> Incident | None:
        stmt = select(Incident).where(Incident.number == number)
        if tenant_id:
            stmt = stmt.where(Incident.tenant_id == tenant_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_correlation_id(self, correlation_id: str, tenant_id: str | None = None) -> Sequence[Incident]:
        stmt = select(Incident).where(Incident.correlation_id == correlation_id)
        if tenant_id:
            stmt = stmt.where(Incident.tenant_id == tenant_id)
        stmt = stmt.order_by(func.coalesce(Incident.opened_at, Incident.sys_created_on).desc(), Incident.number.asc())
        return self.db.execute(stmt).scalars().all()

    def create(self, incident: Incident) -> Incident:
        self.db.add(incident)
        self.db.commit()
        self.db.refresh(incident)
        return incident

    def delete(self, incident: Incident) -> None:
        self.db.delete(incident)
        self.db.commit()
