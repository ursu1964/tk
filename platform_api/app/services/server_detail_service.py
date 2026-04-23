from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.domain.pressure.pressure_score import calculate_pressure_score
from app.integrations.mcp import CmdbClient
from app.repositories.server_repository import ServerRepository


class ServerDetailService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.server_repo = ServerRepository(db)

    def get_server_detail(self, server_id: uuid.UUID) -> dict:
        server = self.server_repo.get_by_id(server_id)
        if server is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Server not found",
            )

        related_applications = self.server_repo.get_related_applications(server_id)
        related_incidents = self.server_repo.list_related_incidents(server_id)
        stats = self.server_repo.get_server_detail_stats(server_id)
        pressure = calculate_pressure_score(list(related_incidents))
        cmdb = CmdbClient(self.db)
        cmdb_context = cmdb.server_context(
            server,
            related_applications=related_applications,
            related_incidents=related_incidents,
        )

        return {
            "id": server.id,
            "hostname": server.hostname,
            "ip_address": server.ip_address,
            "environment": server.environment,
            "created_at": server.created_at,
            "incident_count": stats["incident_count"],
            "application_count": stats["application_count"],
            "pressure": pressure,
            "cmdb_context": cmdb_context,
            "related_applications": [
                {
                    "id": application.id,
                    "name": application.name,
                    "tier": application.tier,
                    "owner": application.owner,
                }
                for application in related_applications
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
