from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.incident import Incident
from app.models.incident_application_link import IncidentApplicationLink
from app.models.incident_server_link import IncidentServerLink
from app.models.report_snapshot import ReportSnapshot
from app.models.server import Server

PRIORITY_WEIGHTS = {
    1: 5,
    2: 4,
    3: 3,
    4: 2,
    5: 1,
    None: 1,
}


class ReportRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_priority_distribution(self, start_at: datetime, end_at: datetime) -> dict[str, int]:
        stmt = (
            select(
                Incident.priority,
                func.count(Incident.sys_id).label("incident_count"),
            )
            .where(Incident.opened_at.is_not(None))
            .where(Incident.opened_at >= start_at)
            .where(Incident.opened_at < end_at)
            .group_by(Incident.priority)
        )
        rows = self.db.execute(stmt).all()

        distribution = {
            "total": 0,
            "p1": 0,
            "p2": 0,
            "p3": 0,
            "p4": 0,
            "p5": 0,
            "unassigned": 0,
        }

        for row in rows:
            count = int(row.incident_count or 0)
            distribution["total"] += count

            if row.priority in {1, 2, 3, 4, 5}:
                distribution[f"p{row.priority}"] += count
            else:
                distribution["unassigned"] += count

        return distribution

    def get_hotspot_servers(self, start_at: datetime, end_at: datetime, limit: int = 10) -> list[dict]:
        stmt = (
            select(
                Server.id.label("server_id"),
                Server.hostname,
                Incident.priority,
                func.count(Incident.sys_id).label("incident_count"),
            )
            .join(IncidentServerLink, IncidentServerLink.server_id == Server.id)
            .join(Incident, Incident.sys_id == IncidentServerLink.incident_id)
            .where(Incident.opened_at.is_not(None))
            .where(Incident.opened_at >= start_at)
            .where(Incident.opened_at < end_at)
            .group_by(Server.id, Server.hostname, Incident.priority)
        )
        rows = self.db.execute(stmt).all()
        aggregate: dict[str, dict] = {}

        for row in rows:
            server_id = str(row.server_id)
            if server_id not in aggregate:
                aggregate[server_id] = {
                    "server_id": server_id,
                    "hostname": row.hostname,
                    "incident_count": 0,
                    "weighted_score": 0,
                }

            weight = PRIORITY_WEIGHTS.get(row.priority, 1)
            incident_count = int(row.incident_count or 0)
            aggregate[server_id]["incident_count"] += incident_count
            aggregate[server_id]["weighted_score"] += incident_count * weight

        return sorted(
            aggregate.values(),
            key=lambda item: (-item["weighted_score"], -item["incident_count"], item["hostname"]),
        )[:limit]

    def get_hotspot_applications(self, start_at: datetime, end_at: datetime, limit: int = 10) -> list[dict]:
        stmt = (
            select(
                Application.id.label("application_id"),
                Application.name,
                Incident.priority,
                func.count(Incident.sys_id).label("incident_count"),
            )
            .join(IncidentApplicationLink, IncidentApplicationLink.application_id == Application.id)
            .join(Incident, Incident.sys_id == IncidentApplicationLink.incident_id)
            .where(Incident.opened_at.is_not(None))
            .where(Incident.opened_at >= start_at)
            .where(Incident.opened_at < end_at)
            .group_by(Application.id, Application.name, Incident.priority)
        )
        rows = self.db.execute(stmt).all()
        aggregate: dict[str, dict] = {}

        for row in rows:
            application_id = str(row.application_id)
            if application_id not in aggregate:
                aggregate[application_id] = {
                    "application_id": application_id,
                    "name": row.name,
                    "incident_count": 0,
                    "weighted_score": 0,
                }

            weight = PRIORITY_WEIGHTS.get(row.priority, 1)
            incident_count = int(row.incident_count or 0)
            aggregate[application_id]["incident_count"] += incident_count
            aggregate[application_id]["weighted_score"] += incident_count * weight

        return sorted(
            aggregate.values(),
            key=lambda item: (-item["weighted_score"], -item["incident_count"], item["name"]),
        )[:limit]

    def get_incident_trends(
        self,
        start_at: datetime,
        end_at: datetime,
        bucket: str = "day",
    ) -> list[dict]:
        if bucket not in {"hour", "day", "week"}:
            raise ValueError("bucket must be one of: hour, day, week")

        stmt = text(
            f"""
            SELECT
                date_trunc('{bucket}', opened_at) AS bucket_start,
                COUNT(sys_id) AS incident_count
            FROM incidents
            WHERE opened_at IS NOT NULL
              AND opened_at >= :start_at
              AND opened_at < :end_at
            GROUP BY date_trunc('{bucket}', opened_at)
            ORDER BY bucket_start ASC
            """
        )
        rows = self.db.execute(stmt, {"start_at": start_at, "end_at": end_at}).all()
        return [
            {
                "bucket_start": row.bucket_start,
                "incident_count": int(row.incident_count or 0),
            }
            for row in rows
        ]

    def get_breach_count(self, start_at: datetime, end_at: datetime) -> int:
        stmt = (
            select(func.count(Incident.sys_id))
            .where(Incident.opened_at.is_not(None))
            .where(Incident.opened_at >= start_at)
            .where(Incident.opened_at < end_at)
            .where(Incident.sla_due.is_not(None))
            .where(Incident.closed_at.is_(None))
            .where(Incident.sla_due < func.now())
        )
        return int(self.db.execute(stmt).scalar() or 0)

    def get_snapshot_by_id(self, snapshot_id):
        stmt = select(ReportSnapshot).where(ReportSnapshot.id == snapshot_id)
        return self.db.execute(stmt).scalar_one_or_none()
