from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from sqlalchemy.orm import Session

from app.core.config import settings
from app.integrations.mcp.base_client import BaseMcpClient
from app.models.application import Application
from app.models.incident import Incident
from app.models.server import Server


def _first_text(*values: Any) -> str | None:
    for value in values:
        if value is None:
            continue
        text = str(value).strip()
        if text:
            return text
    return None


def _priority_band(priority: int | None) -> str:
    if priority is None:
        return "unknown"
    if priority <= 1:
        return "critical"
    if priority == 2:
        return "high"
    if priority == 3:
        return "medium"
    return "low"


def _is_customer_facing(tier: str | None, environment: str | None, priority: int | None) -> bool:
    tier_text = (tier or "").strip().lower()
    env_text = (environment or "").strip().lower()
    return tier_text in {"1", "tier-1", "tier1", "critical"} or env_text in {"prod", "production", "live"} or (priority or 0) <= 2


def _blast_radius_label(dependency_count: int, customer_facing: bool) -> str:
    if dependency_count <= 1 and not customer_facing:
        return "Contained blast radius"
    if dependency_count <= 3 and customer_facing:
        return "Moderate customer-facing blast radius"
    if dependency_count <= 5:
        return "Shared dependency blast radius"
    return "Wide blast radius across multiple services"


def _business_effect_label(owner_team: str | None, dependency_count: int, customer_facing: bool) -> str:
    owner = owner_team or "the owning team"
    if dependency_count == 0:
        return f"{owner} should verify the dependency map because the visible impact is still limited in the current data."
    if customer_facing:
        return f"{owner} should treat this as customer-facing pressure because it can affect multiple services at once."
    return f"{owner} should focus on the shared dependency path because this issue may spread across the linked stack."


def _link_rows(items: Iterable[Any], *, kind: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for item in items:
        if kind == "server":
            rows.append(
                {
                    "id": str(item.id),
                    "hostname": getattr(item, "hostname", None),
                    "ip_address": getattr(item, "ip_address", None),
                    "environment": getattr(item, "environment", None),
                }
            )
        else:
            rows.append(
                {
                    "id": str(item.id),
                    "name": getattr(item, "name", None),
                    "tier": getattr(item, "tier", None),
                    "owner": getattr(item, "owner", None),
                }
            )
    return rows


class CmdbClient:
    def __init__(self, db: Session, base_client: BaseMcpClient | None = None) -> None:
        self.db = db
        self.base_client = base_client or BaseMcpClient(settings.MCP_CMDB_URL, settings.MCP_TIMEOUT_SECONDS)

    def _remote_context(self, path: str) -> dict[str, Any] | None:
        return self.base_client.get_json(path)

    def incident_context(
        self,
        incident: Incident,
        *,
        related_servers: Iterable[Any] | None = None,
        related_applications: Iterable[Any] | None = None,
    ) -> dict[str, Any]:
        remote = self._remote_context(f"/cmdb/incidents/{incident.sys_id}/context")
        if remote:
            remote.setdefault("source", "remote")
            return remote

        servers = list(related_servers or [])
        applications = list(related_applications or [])
        owner_team = _first_text(incident.assignment_group, incident.assigned_to, *(getattr(application, "owner", None) for application in applications))
        tier = _first_text(*(getattr(application, "tier", None) for application in applications))
        environment = _first_text(*(getattr(server, "environment", None) for server in servers), incident.u_source_system, "unknown")
        customer_facing = _is_customer_facing(tier, environment, incident.priority)
        dependency_count = len(servers) + len(applications)

        return {
            "source": "local",
            "owner_team": owner_team,
            "tier": tier,
            "environment": environment,
            "customer_facing": customer_facing,
            "criticality": _priority_band(incident.priority),
            "dependency_count": dependency_count,
            "blast_radius": _blast_radius_label(dependency_count, customer_facing),
            "business_effect": _business_effect_label(owner_team, dependency_count, customer_facing),
            "linked_servers": _link_rows(servers, kind="server"),
            "linked_applications": _link_rows(applications, kind="application"),
        }

    def application_context(
        self,
        application: Application,
        *,
        related_servers: Iterable[Any] | None = None,
        related_incidents: Iterable[Any] | None = None,
    ) -> dict[str, Any]:
        remote = self._remote_context(f"/cmdb/applications/{application.id}/context")
        if remote:
            remote.setdefault("source", "remote")
            return remote

        servers = list(related_servers or [])
        incidents = list(related_incidents or [])
        dependency_count = len(servers) + len(incidents)
        environment = _first_text(*(getattr(server, "environment", None) for server in servers), "unknown")
        customer_facing = _is_customer_facing(application.tier, environment, min((getattr(incident, "priority", None) or 5) for incident in incidents) if incidents else None)

        return {
            "source": "local",
            "owner_team": application.owner,
            "tier": application.tier,
            "environment": environment,
            "customer_facing": customer_facing,
            "criticality": "high" if application.tier in {"1", "tier-1", "tier1"} else "medium" if application.tier in {"2", "tier-2", "tier2"} else "low",
            "dependency_count": dependency_count,
            "blast_radius": _blast_radius_label(dependency_count, customer_facing),
            "business_effect": _business_effect_label(application.owner, dependency_count, customer_facing),
            "linked_servers": _link_rows(servers, kind="server"),
            "linked_incidents": [
                {
                    "sys_id": str(incident.sys_id),
                    "number": getattr(incident, "number", None),
                    "priority": getattr(incident, "priority", None),
                    "state": getattr(incident, "state", None),
                }
                for incident in incidents
            ],
        }

    def server_context(
        self,
        server: Server,
        *,
        related_applications: Iterable[Any] | None = None,
        related_incidents: Iterable[Any] | None = None,
    ) -> dict[str, Any]:
        remote = self._remote_context(f"/cmdb/servers/{server.id}/context")
        if remote:
            remote.setdefault("source", "remote")
            return remote

        applications = list(related_applications or [])
        incidents = list(related_incidents or [])
        dependency_count = len(applications) + len(incidents)
        owner_team = _first_text(*(getattr(application, "owner", None) for application in applications))
        tier = _first_text(*(getattr(application, "tier", None) for application in applications))
        customer_facing = _is_customer_facing(tier, server.environment, min((getattr(incident, "priority", None) or 5) for incident in incidents) if incidents else None)

        return {
            "source": "local",
            "owner_team": owner_team,
            "tier": tier,
            "environment": server.environment,
            "customer_facing": customer_facing,
            "criticality": "high" if customer_facing else "medium" if dependency_count > 1 else "low",
            "dependency_count": dependency_count,
            "blast_radius": _blast_radius_label(dependency_count, customer_facing),
            "business_effect": _business_effect_label(owner_team, dependency_count, customer_facing),
            "linked_applications": _link_rows(applications, kind="application"),
            "linked_incidents": [
                {
                    "sys_id": str(incident.sys_id),
                    "number": getattr(incident, "number", None),
                    "priority": getattr(incident, "priority", None),
                    "state": getattr(incident, "state", None),
                }
                for incident in incidents
            ],
        }
