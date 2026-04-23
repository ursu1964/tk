from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.pressure.pressure_score import PRESSURE_WEIGHTS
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

        servers = self.db.execute(select(Server)).scalars().all()
        applications = self.db.execute(select(Application)).scalars().all()
        links = self.db.execute(select(ServerApplicationLink)).scalars().all()
        server_links = self.db.execute(select(IncidentServerLink)).scalars().all()
        application_links = self.db.execute(select(IncidentApplicationLink)).scalars().all()

        server_scores: dict[str, float] = {}
        application_scores: dict[str, float] = {}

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

        for link in server_links:
            hostname = server_name_by_id.get(link.server_id)
            if hostname:
                server_scores[hostname] = server_scores.get(hostname, 0.0) + _incident_score(link.incident.priority if link.incident else None)

        for link in application_links:
            name = app_name_by_id.get(link.application_id)
            if name:
                application_scores[name] = application_scores.get(name, 0.0) + _incident_score(link.incident.priority if link.incident else None)

        for server in servers:
            node_name = f"server:{server.hostname}"
            base_chaos[node_name] = min(1.0, server_scores.get(server.hostname, 0.0) / 24.0)

        for application in applications:
            node_name = f"application:{application.name}"
            base_chaos[node_name] = min(1.0, application_scores.get(application.name, 0.0) / 24.0)

        effective_chaos = propagate_chaos(graph, base_chaos, damping=0.3, iterations=2)
        critical_nodes = sorted(
            [
                {
                    "node": node,
                    "base_chaos": round(base_chaos.get(node, 0.0), 4),
                    "effective_chaos": round(score, 4),
                    "kind": graph.nodes.get(node, {}).get("kind", "unknown"),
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
            return {
                "node_id": node_id,
                "kind": kind,
                "label": server.hostname,
                "metadata": {
                    "id": str(server.id),
                    "ip_address": server.ip_address,
                    "environment": server.environment,
                    "created_at": server.created_at.isoformat() if server.created_at else None,
                },
                "base_chaos": round(base_chaos.get(node_id, 0.0), 4),
                "effective_chaos": round(effective_chaos.get(node_id, 0.0), 4),
                "upstream": upstream,
                "downstream": neighbors,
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
            return {
                "node_id": node_id,
                "kind": kind,
                "label": application.name,
                "metadata": {
                    "id": str(application.id),
                    "tier": application.tier,
                    "owner": application.owner,
                    "created_at": application.created_at.isoformat() if application.created_at else None,
                },
                "base_chaos": round(base_chaos.get(node_id, 0.0), 4),
                "effective_chaos": round(effective_chaos.get(node_id, 0.0), 4),
                "upstream": upstream,
                "downstream": neighbors,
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
