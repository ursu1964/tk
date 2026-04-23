from __future__ import annotations

from app.simulation.core.state import EventEntity, SystemState


def scenario_dependency_break(state: SystemState) -> None:
    if not state.services:
        return
    target = state.services[0]
    target.health = max(0.0, target.health - 0.5)
    state.events.append(EventEntity(source=target.name, severity="high", code="DEPENDENCY_BREAK"))
