from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.domain.correlation.correlation_confidence import calculate_correlation_confidence
from app.domain.sla.breach_risk import calculate_breach_risk
from app.domain.sla.sla_status import derive_sla_status
from app.integrations.mcp import CmdbClient, TicketingClient
from app.repositories.event_repository import EventRepository
from app.repositories.incident_repository import IncidentRepository


class IncidentDetailService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.incident_repo = IncidentRepository(db)
        self.event_repo = EventRepository(db)

    def get_incident_detail(self, incident_id: uuid.UUID, tenant_id: str | None = None) -> dict:
        incident = self.incident_repo.get_by_sys_id(incident_id, tenant_id=tenant_id)
        if incident is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Incident not found",
            )

        events = self.event_repo.list_by_incident(incident_id)
        related_servers = []
        for link in incident.server_links:
            server = getattr(link, "server", None)
            if server is not None:
                related_servers.append(server)

        related_applications = []
        for link in incident.application_links:
            application = getattr(link, "application", None)
            if application is not None:
                related_applications.append(application)

        related_server_ids = [str(server.id) for server in related_servers]
        related_application_ids = [str(application.id) for application in related_applications]
        related_event_ids = [str(event.id) for event in events]
        environment = next(
            (server.environment for server in related_servers if getattr(server, "environment", None)),
            incident.u_source_system or "unknown",
        )
        cmdb = CmdbClient(self.db)
        ticketing = TicketingClient(self.db)
        cmdb_context = cmdb.incident_context(
            incident,
            related_servers=related_servers,
            related_applications=related_applications,
        )
        ticketing_context = ticketing.incident_context(incident)

        sla_status = derive_sla_status(
            opened_at=incident.opened_at,
            sla_due=incident.sla_due,
            resolved_at=incident.resolved_at,
            closed_at=incident.closed_at,
            state=incident.state,
        )

        breach_risk_score = calculate_breach_risk(
            opened_at=incident.opened_at,
            sla_due=incident.sla_due,
            priority=incident.priority,
        )
        if breach_risk_score >= 0.85:
            breach_risk_label = "critical"
        elif breach_risk_score >= 0.65:
            breach_risk_label = "high"
        elif breach_risk_score >= 0.40:
            breach_risk_label = "medium"
        else:
            breach_risk_label = "low"

        correlation_confidence = []
        for event in events:
            score = calculate_correlation_confidence(incident=incident, event=event)
            if score >= 0.85:
                level = "strong"
            elif score >= 0.60:
                level = "moderate"
            else:
                level = "weak"

            correlation_confidence.append(
                {
                    "event_id": str(event.id),
                    "score": score,
                    "level": level,
                    "source": getattr(event, "source", None),
                    "event_time": event.event_time,
                    "message": getattr(event, "message", None),
                }
            )

        return {
            "sys_id": incident.sys_id,
            "number": incident.number,
            "category": incident.category,
            "subcategory": incident.subcategory,
            "cmdb_ci": incident.cmdb_ci,
            "business_service": incident.business_service,
            "service_offering": incident.service_offering,
            "assignment_group": incident.assignment_group,
            "assigned_to": incident.assigned_to,
            "state": incident.state,
            "incident_state": incident.incident_state,
            "active": incident.active,
            "reopen_count": incident.reopen_count,
            "impact": incident.impact,
            "urgency": incident.urgency,
            "priority": incident.priority,
            "short_description": incident.short_description,
            "description": incident.description,
            "opened_at": incident.opened_at,
            "resolved_at": incident.resolved_at,
            "closed_at": incident.closed_at,
            "due_date": incident.due_date,
            "sla_due": incident.sla_due,
            "close_code": incident.close_code,
            "close_notes": incident.close_notes,
            "correlation_id": incident.correlation_id,
            "correlation_display": incident.correlation_display,
            "u_alert_id": incident.u_alert_id,
            "u_source_system": incident.u_source_system,
            "sys_created_on": incident.sys_created_on,
            "sys_created_by": incident.sys_created_by,
            "sys_updated_on": incident.sys_updated_on,
            "sys_updated_by": incident.sys_updated_by,
            "sla": {
                "status": sla_status,
                "opened_at": incident.opened_at,
                "sla_due": incident.sla_due,
                "resolved_at": incident.resolved_at,
                "closed_at": incident.closed_at,
            },
            "breach_risk": {
                "score": breach_risk_score,
                "label": breach_risk_label,
            },
            "correlation_confidence": correlation_confidence,
            "cmdb_context": cmdb_context,
            "ticketing_context": ticketing_context,
            "related_servers": [
                {
                    "id": server.id,
                    "hostname": server.hostname,
                    "ip_address": server.ip_address,
                    "environment": server.environment,
                }
                for server in related_servers
            ],
            "related_applications": [
                {
                    "id": application.id,
                    "name": application.name,
                    "tier": application.tier,
                    "owner": application.owner,
                }
                for application in related_applications
            ],
            "related_events": [
                {
                    "id": event.id,
                    "event_time": event.event_time,
                    "source": event.source,
                    "severity": event.severity,
                    "message": event.message,
                    "correlation_id": event.correlation_id,
                }
                for event in events
            ],
            "business_duration": incident.business_duration,
            "calendar_duration": incident.calendar_duration,
            "parent_incident": incident.parent_incident,
            "problem_id": incident.problem_id,
            "change_request": incident.change_request,
            "caused_by": incident.caused_by,
            "related_records": incident.related_records,
            "work_notes": incident.work_notes,
            "comments": incident.comments,
            "execution_context": {
                "incident_id": str(incident.sys_id),
                "correlation_id": incident.correlation_id,
                "cmdb_ci": incident.cmdb_ci,
                "priority": incident.priority,
                "environment": environment,
                "owner_team": cmdb_context.get("owner_team"),
                "customer_facing": cmdb_context.get("customer_facing"),
                "criticality": cmdb_context.get("criticality"),
                "related_servers": related_server_ids,
                "related_applications": related_application_ids,
                "related_events": related_event_ids,
            },
        }
