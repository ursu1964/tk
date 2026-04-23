from __future__ import annotations

from dataclasses import dataclass, field

from app.simulation.core.dependency_graph import DependencyGraph


@dataclass
class ServiceEntity:
    name: str
    health: float = 1.0
    load: float = 0.0


@dataclass
class ServerEntity:
    name: str
    health: float = 1.0


@dataclass
class ApplicationEntity:
    name: str
    health: float = 1.0


@dataclass
class IncidentEntity:
    service: str
    priority: int
    severity: str = "medium"
    age: int = 0


@dataclass
class EventEntity:
    source: str
    severity: str
    code: str


@dataclass
class SystemState:
    services: list[ServiceEntity] = field(default_factory=list)
    servers: list[ServerEntity] = field(default_factory=list)
    applications: list[ApplicationEntity] = field(default_factory=list)
    incidents: list[IncidentEntity] = field(default_factory=list)
    events: list[EventEntity] = field(default_factory=list)
    metrics: dict = field(default_factory=dict)
    dependency_graph: DependencyGraph = field(default_factory=DependencyGraph)

    def snapshot(self) -> dict:
        return {
            "services": [{"name": item.name, "health": item.health, "load": item.load} for item in self.services],
            "servers": [{"name": item.name, "health": item.health} for item in self.servers],
            "applications": [{"name": item.name, "health": item.health} for item in self.applications],
            "incidents": [
                {
                    "service": item.service,
                    "priority": item.priority,
                    "severity": item.severity,
                    "age": item.age,
                }
                for item in self.incidents
            ],
            "events": [
                {
                    "source": item.source,
                    "severity": item.severity,
                    "code": item.code,
                }
                for item in self.events
            ],
            "metrics": self.metrics.copy(),
            "dependencies": self.dependency_graph.graph.copy(),
        }
