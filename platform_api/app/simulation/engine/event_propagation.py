from __future__ import annotations

import random

from app.simulation.core.state import IncidentEntity, SystemState


def create_incident(state: SystemState, *, priority: int, affected_service: str, severity: str = "medium") -> None:
    state.incidents.append(IncidentEntity(service=affected_service, priority=priority, severity=severity))


def propagate_failures(state: SystemState) -> None:
    new_incidents: list[IncidentEntity] = []
    for incident in state.incidents:
        impacted = state.dependency_graph.get_impacted(incident.service)
        for target in impacted:
            if random.random() < 0.3:
                new_incidents.append(IncidentEntity(service=target, priority=incident.priority, severity=incident.severity, age=0))
    state.incidents.extend(new_incidents)
