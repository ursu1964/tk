from __future__ import annotations

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.event_incident_link import EventIncidentLink
from app.models.incident import Incident
from app.models.incident_server_link import IncidentServerLink
from app.models.server import Server


class AnalyticsRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def incident_counts_by_priority(self, tenant_id: str | None = None):
        stmt = select(
            Incident.priority,
            func.count(Incident.sys_id).label("incident_count"),
        )
        if tenant_id:
            stmt = stmt.where(Incident.tenant_id == tenant_id)
        stmt = stmt.group_by(Incident.priority).order_by(Incident.priority.asc())
        return self.db.execute(stmt).all()

    def incident_counts_by_server(self, tenant_id: str | None = None):
        stmt = (
            select(
                Server.id,
                Server.hostname,
                func.count(IncidentServerLink.incident_id).label("incident_count"),
            )
            .join(IncidentServerLink, IncidentServerLink.server_id == Server.id)
            .join(Incident, Incident.sys_id == IncidentServerLink.incident_id)
        )
        if tenant_id:
            stmt = stmt.where(Incident.tenant_id == tenant_id)
        stmt = stmt.group_by(Server.id, Server.hostname).order_by(func.count(IncidentServerLink.incident_id).desc(), Server.hostname.asc())
        return self.db.execute(stmt).all()

    def event_correlation_counts(self, tenant_id: str | None = None):
        stmt = (
            select(
                Event.correlation_id,
                func.count(func.distinct(EventIncidentLink.incident_id)).label("linked_incident_count"),
                func.count(func.distinct(Event.id)).label("linked_event_count"),
            )
            .join(EventIncidentLink, EventIncidentLink.event_id == Event.id)
            .join(Incident, Incident.sys_id == EventIncidentLink.incident_id)
        )
        if tenant_id:
            stmt = stmt.where(Incident.tenant_id == tenant_id)
        stmt = stmt.group_by(Event.correlation_id).order_by(func.count(func.distinct(EventIncidentLink.incident_id)).desc())
        return self.db.execute(stmt).all()

    def get_sla_breaches(self, limit: int = 100, tenant_id: str | None = None):
        stmt = text(
            """
            SELECT
                sys_id,
                number,
                state,
                priority,
                opened_at,
                sla_due,
                EXTRACT(EPOCH FROM (NOW() - sla_due)) / 60 AS minutes_past_sla
            FROM incidents
            WHERE sla_due IS NOT NULL
              AND closed_at IS NULL
              AND NOW() > sla_due
              AND (:tenant_id IS NULL OR tenant_id = :tenant_id)
            ORDER BY sla_due ASC
            LIMIT :limit
            """
        )
        return self.db.execute(stmt, {"limit": limit, "tenant_id": tenant_id}).all()

    def active_incident_counts_by_priority(self, tenant_id: str | None = None):
        stmt = select(
            Incident.priority,
            func.count(Incident.sys_id).label("active_incident_count"),
        ).where(Incident.active.is_(True))
        if tenant_id:
            stmt = stmt.where(Incident.tenant_id == tenant_id)
        stmt = stmt.group_by(Incident.priority).order_by(Incident.priority.asc())
        return self.db.execute(stmt).all()

    def server_incident_priority_breakdown(self, tenant_id: str | None = None):
        stmt = (
            select(
                Server.id.label("server_id"),
                Server.hostname,
                Incident.priority,
                func.count(Incident.sys_id).label("incident_count"),
            )
            .join(IncidentServerLink, IncidentServerLink.server_id == Server.id)
            .join(Incident, Incident.sys_id == IncidentServerLink.incident_id)
            .group_by(Server.id, Server.hostname, Incident.priority)
        )
        if tenant_id:
            stmt = stmt.where(Incident.tenant_id == tenant_id)
        return self.db.execute(stmt).all()

    def incidents_over_time(self, bucket: str = "day", limit: int = 90, tenant_id: str | None = None):
        if bucket not in {"hour", "day", "week"}:
            raise ValueError("bucket must be one of: hour, day, week")

        tenant_clause = "AND tenant_id = :tenant_id" if tenant_id else ""
        stmt = text(
            f"""
            SELECT
                date_trunc('{bucket}', opened_at) AS bucket_start,
                COUNT(sys_id) AS incident_count
            FROM incidents
            WHERE opened_at IS NOT NULL
            {tenant_clause}
            GROUP BY date_trunc('{bucket}', opened_at)
            ORDER BY bucket_start DESC
            LIMIT :limit
            """
        )
        params = {"limit": limit}
        if tenant_id:
            params["tenant_id"] = tenant_id
        return list(reversed(self.db.execute(stmt, params).all()))

    def total_open_incidents(self, tenant_id: str | None = None) -> int:
        stmt = select(func.count(Incident.sys_id)).where(Incident.active.is_(True))
        if tenant_id:
            stmt = stmt.where(Incident.tenant_id == tenant_id)
        return int(self.db.execute(stmt).scalar() or 0)

    def total_sla_breach_count(self, tenant_id: str | None = None) -> int:
        stmt = text(
            """
            SELECT COUNT(sys_id)
            FROM incidents
            WHERE sla_due IS NOT NULL
              AND closed_at IS NULL
              AND NOW() > sla_due
              AND (:tenant_id IS NULL OR tenant_id = :tenant_id)
            """
        )
        return int(self.db.execute(stmt, {"tenant_id": tenant_id}).scalar() or 0)
