from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.domain.pressure.pressure_score import calculate_pressure_score
from app.integrations.mcp import CmdbClient
from app.repositories.application_repository import ApplicationRepository


class ApplicationDetailService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.application_repo = ApplicationRepository(db)

    def get_application_detail(self, application_id: uuid.UUID) -> dict:
        application = self.application_repo.get_by_id(application_id)
        if application is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Application not found",
            )

        related_servers = self.application_repo.get_related_servers(application_id)
        related_incidents = self.application_repo.list_related_incidents(application_id)
        stats = self.application_repo.get_application_detail_stats(application_id)
        pressure = calculate_pressure_score(list(related_incidents))
        cmdb = CmdbClient(self.db)
        cmdb_context = cmdb.application_context(
            application,
            related_servers=related_servers,
            related_incidents=related_incidents,
        )

        return {
            "id": application.id,
            "name": application.name,
            "tier": application.tier,
            "owner": application.owner,
            "created_at": application.created_at,
            "server_count": stats["server_count"],
            "incident_count": stats["incident_count"],
            "pressure": pressure,
            "cmdb_context": cmdb_context,
            "related_servers": [
                {
                    "id": server.id,
                    "hostname": server.hostname,
                    "ip_address": server.ip_address,
                    "environment": server.environment,
                }
                for server in related_servers
            ],
            "related_incidents": [
                {
                    "sys_id": incident.sys_id,
                    "number": incident.number,
                    "priority": incident.priority,
                    "state": incident.state,
                    "short_description": incident.short_description,
                    "opened_at": incident.opened_at,
                }
                for incident in related_incidents
            ],
        }
