from __future__ import annotations

import random

from app.simulation.core.state import EventEntity, SystemState
from app.simulation.engine.event_propagation import create_incident


def _pick_critical_service(state: SystemState) -> str:
    if state.services:
        return sorted(state.services, key=lambda item: (item.health, -item.load))[0].name
    return "unknown-service"


def scenario_p1_outage(state: SystemState) -> None:
    service = _pick_critical_service(state)
    create_incident(state, priority=1, affected_service=service, severity="critical")
    state.events.append(EventEntity(source=service, severity="critical", code="P1_OUTAGE"))


def scenario_degradation(state: SystemState) -> None:
    for service in state.services:
        if random.random() < 0.1:
            service.health = max(0.1, service.health - 0.2)
            service.load = min(1.0, service.load + 0.15)
            state.events.append(EventEntity(source=service.name, severity="medium", code="DEGRADATION"))


def scenario_event_storm(state: SystemState) -> None:
    for index in range(100):
        state.events.append(EventEntity(source="storm", severity="high", code=f"EVENT_{index}"))
