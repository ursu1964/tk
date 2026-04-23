from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.pressure.pressure_score import PRESSURE_WEIGHTS
from app.integrations.mcp import CmdbClient
from app.domain.topology.graph import ServiceGraph
from app.domain.topology.propagation import propagate_chaos
from app.models.application import Application
from app.models.incident import Incident
from app.models.incident_application_link import IncidentApplicationLink
from app.models.incident_server_link import IncidentServerLink
from app.models.server import Server
from app.models.server_application_link import ServerApplicationLink


def _incident_score(priority: int | None) -> float:
    return float(PRESSURE_WEIGHTS.get(priority or 5, 1))


class TopologyService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def build_status(self) -> dict:
        graph = ServiceGraph()
        base_chaos: dict[str, float] = {}
        cmdb = CmdbClient(self.db)

        servers = self.db.execute(select(Server)).scalars().all()
        applications = self.db.execute(select(Application)).scalars().all()
        links = self.db.execute(select(ServerApplicationLink)).scalars().all()
        server_links = self.db.execute(select(IncidentServerLink)).scalars().all()
        application_links = self.db.execute(select(IncidentApplicationLink)).scalars().all()

        server_scores: dict[str, float] = {}
        application_scores: dict[str, float] = {}
        server_applications: dict[str, list[Application]] = {str(server.id): [] for server in servers}
        application_servers: dict[str, list[Server]] = {str(application.id): [] for application in applications}
        server_incidents: dict[str, list[Incident]] = {str(server.id): [] for server in servers}
        application_incidents: dict[str, list[Incident]] = {str(application.id): [] for application in applications}
        server_contexts: dict[str, dict] = {}
        application_contexts: dict[str, dict] = {}

        for server in servers:
            node_name = f"server:{server.hostname}"
            graph.add_service(node_name, {"kind": "server", "id": str(server.id)})

        for application in applications:
            node_name = f"application:{application.name}"
            graph.add_service(node_name, {"kind": "application", "id": str(application.id)})

        server_name_by_id = {server.id: server.hostname for server in servers}
        app_name_by_id = {application.id: application.name for application in applications}

        for link in links:
            src = f"server:{server_name_by_id.get(link.server_id, link.server_id)}"
            dst = f"application:{app_name_by_id.get(link.application_id, link.application_id)}"
            graph.add_dependency(src, dst)
            server_applications.setdefault(str(link.server_id), []).append(link.application)
            application_servers.setdefault(str(link.application_id), []).append(link.server)

        for link in server_links:
            hostname = server_name_by_id.get(link.server_id)
            if hostname:
                server_scores[hostname] = server_scores.get(hostname, 0.0) + _incident_score(link.incident.priority if link.incident else None)
            if link.incident is not None:
                server_incidents.setdefault(str(link.server_id), []).append(link.incident)

        for link in application_links:
            name = app_name_by_id.get(link.application_id)
            if name:
                application_scores[name] = application_scores.get(name, 0.0) + _incident_score(link.incident.priority if link.incident else None)
            if link.incident is not None:
                application_incidents.setdefault(str(link.application_id), []).append(link.incident)

        for server in servers:
            node_name = f"server:{server.hostname}"
            base_chaos[node_name] = min(1.0, server_scores.get(server.hostname, 0.0) / 24.0)
            server_contexts[str(server.id)] = cmdb.server_context(
                server,
                related_applications=server_applications.get(str(server.id), []),
                related_incidents=server_incidents.get(str(server.id), []),
            )

        for application in applications:
            node_name = f"application:{application.name}"
            base_chaos[node_name] = min(1.0, application_scores.get(application.name, 0.0) / 24.0)
            application_contexts[str(application.id)] = cmdb.application_context(
                application,
                related_servers=application_servers.get(str(application.id), []),
                related_incidents=application_incidents.get(str(application.id), []),
            )

        effective_chaos = propagate_chaos(graph, base_chaos, damping=0.3, iterations=2)
        critical_nodes = sorted(
            [
                {
                    "node": node,
                    "base_chaos": round(base_chaos.get(node, 0.0), 4),
                    "effective_chaos": round(score, 4),
                    "kind": graph.nodes.get(node, {}).get("kind", "unknown"),
                    "owner_team": (
                        server_contexts.get(graph.nodes.get(node, {}).get("id", ""), {}).get("owner_team")
                        if graph.nodes.get(node, {}).get("kind") == "server"
                        else application_contexts.get(graph.nodes.get(node, {}).get("id", ""), {}).get("owner_team")
                    ),
                    "customer_facing": bool(
                        (
                            server_contexts.get(graph.nodes.get(node, {}).get("id", ""), {}).get("customer_facing")
                            if graph.nodes.get(node, {}).get("kind") == "server"
                            else application_contexts.get(graph.nodes.get(node, {}).get("id", ""), {}).get("customer_facing")
                        )
                    ),
                    "dependency_count": int(
                        (
                            server_contexts.get(graph.nodes.get(node, {}).get("id", ""), {}).get("dependency_count", 0)
                            if graph.nodes.get(node, {}).get("kind") == "server"
                            else application_contexts.get(graph.nodes.get(node, {}).get("id", ""), {}).get("dependency_count", 0)
                        )
                    ),
                    "blast_radius": (
                        server_contexts.get(graph.nodes.get(node, {}).get("id", ""), {}).get("blast_radius")
                        if graph.nodes.get(node, {}).get("kind") == "server"
                        else application_contexts.get(graph.nodes.get(node, {}).get("id", ""), {}).get("blast_radius")
                    ),
                }
                for node, score in effective_chaos.items()
            ],
            key=lambda item: item["effective_chaos"],
            reverse=True,
        )

        return {
            "node_count": len(graph.nodes),
            "edge_count": sum(len(destinations) for destinations in graph.edges.values()),
            "graph": graph.edges,
            "base_chaos": {node: round(score, 4) for node, score in base_chaos.items()},
            "effective_chaos": {node: round(score, 4) for node, score in effective_chaos.items()},
            "critical_nodes": critical_nodes[:5],
            "system_chaos": round(max(effective_chaos.values()) if effective_chaos else 0.0, 4),
        }

    def build_node_detail(self, node_id: str) -> dict | None:
        status = self.build_status()
        graph = status["graph"]
        base_chaos = status["base_chaos"]
        effective_chaos = status["effective_chaos"]
        cmdb = CmdbClient(self.db)
        if node_id not in base_chaos and node_id not in effective_chaos:
            return None

        neighbors = graph.get(node_id, [])
        upstream = [src for src, destinations in graph.items() if node_id in destinations]
        kind, value = node_id.split(":", 1) if ":" in node_id else ("unknown", node_id)

        if kind == "server":
            server = self.db.execute(select(Server).where(Server.hostname == value)).scalar_one_or_none()
            if server is None:
                return None
            related_incidents = (
                self.db.execute(
                    select(Incident)
                    .join(IncidentServerLink)
                    .where(IncidentServerLink.server_id == server.id)
                    .order_by(Incident.opened_at.desc().nullslast())
                )
                .scalars()
                .all()
            )
            related_applications = (
                self.db.execute(
                    select(Application)
                    .join(ServerApplicationLink)
                    .where(ServerApplicationLink.server_id == server.id)
                    .order_by(Application.name.asc())
                )
                .scalars()
                .all()
            )
            cmdb_context = cmdb.server_context(
                server,
                related_applications=related_applications,
                related_incidents=related_incidents,
            )
            return {
                "node_id": node_id,
                "kind": kind,
                "label": server.hostname,
                "metadata": {
                    "id": str(server.id),
                    "ip_address": server.ip_address,
                    "environment": server.environment,
                    "created_at": server.created_at.isoformat() if server.created_at else None,
                    "owner_team": cmdb_context.get("owner_team"),
                    "tier": cmdb_context.get("tier"),
                    "customer_facing": cmdb_context.get("customer_facing"),
                    "criticality": cmdb_context.get("criticality"),
                    "blast_radius": cmdb_context.get("blast_radius"),
                    "dependency_count": cmdb_context.get("dependency_count", 0),
                    "business_effect": cmdb_context.get("business_effect"),
                    "cmdb_source": cmdb_context.get("source"),
                },
                "base_chaos": round(base_chaos.get(node_id, 0.0), 4),
                "effective_chaos": round(effective_chaos.get(node_id, 0.0), 4),
                "upstream": upstream,
                "downstream": neighbors,
                "cmdb_context": cmdb_context,
                "related_incidents": [
                    {
                        "sys_id": str(incident.sys_id),
                        "number": incident.number,
                        "priority": incident.priority,
                        "state": incident.state,
                        "short_description": incident.short_description,
                        "opened_at": incident.opened_at.isoformat() if incident.opened_at else None,
                    }
                    for incident in related_incidents
                ],
                "related_applications": [
                    {
                        "id": str(application.id),
                        "name": application.name,
                        "tier": application.tier,
                        "owner": application.owner,
                    }
                    for application in related_applications
                ],
            }

        if kind == "application":
            application = self.db.execute(select(Application).where(Application.name == value)).scalar_one_or_none()
            if application is None:
                return None
            related_incidents = (
                self.db.execute(
                    select(Incident)
                    .join(IncidentApplicationLink)
                    .where(IncidentApplicationLink.application_id == application.id)
                    .order_by(Incident.opened_at.desc().nullslast())
                )
                .scalars()
                .all()
            )
            related_servers = (
                self.db.execute(
                    select(Server)
                    .join(ServerApplicationLink)
                    .where(ServerApplicationLink.application_id == application.id)
                    .order_by(Server.hostname.asc())
                )
                .scalars()
                .all()
            )
            cmdb_context = cmdb.application_context(
                application,
                related_servers=related_servers,
                related_incidents=related_incidents,
            )
            return {
                "node_id": node_id,
                "kind": kind,
                "label": application.name,
                "metadata": {
                    "id": str(application.id),
                    "tier": application.tier,
                    "owner": application.owner,
                    "created_at": application.created_at.isoformat() if application.created_at else None,
                    "owner_team": cmdb_context.get("owner_team"),
                    "customer_facing": cmdb_context.get("customer_facing"),
                    "criticality": cmdb_context.get("criticality"),
                    "blast_radius": cmdb_context.get("blast_radius"),
                    "dependency_count": cmdb_context.get("dependency_count", 0),
                    "business_effect": cmdb_context.get("business_effect"),
                    "cmdb_source": cmdb_context.get("source"),
                },
                "base_chaos": round(base_chaos.get(node_id, 0.0), 4),
                "effective_chaos": round(effective_chaos.get(node_id, 0.0), 4),
                "upstream": upstream,
                "downstream": neighbors,
                "cmdb_context": cmdb_context,
                "related_incidents": [
                    {
                        "sys_id": str(incident.sys_id),
                        "number": incident.number,
                        "priority": incident.priority,
                        "state": incident.state,
                        "short_description": incident.short_description,
                        "opened_at": incident.opened_at.isoformat() if incident.opened_at else None,
                    }
                    for incident in related_incidents
                ],
                "related_servers": [
                    {
                        "id": str(server.id),
                        "hostname": server.hostname,
                        "ip_address": server.ip_address,
                        "environment": server.environment,
                    }
                    for server in related_servers
                ],
            }

        return {
            "node_id": node_id,
            "kind": kind,
            "label": node_id,
            "metadata": {},
            "base_chaos": round(base_chaos.get(node_id, 0.0), 4),
            "effective_chaos": round(effective_chaos.get(node_id, 0.0), 4),
            "upstream": upstream,
            "downstream": neighbors,
            "related_incidents": [],
        }
