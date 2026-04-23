from __future__ import annotations

import random

from app.simulation.core.state import EventEntity, SystemState


def inject_chaos(state: SystemState, intensity: float = 0.5) -> list[str]:
    injected: list[str] = []
    for service in state.services:
        if random.random() < intensity:
            service.health = max(0.0, service.health - (0.2 + (intensity * 0.3)))
            service.load = min(1.0, service.load + intensity * 0.2)
            injected.append(service.name)
            state.events.append(EventEntity(source=service.name, severity="medium", code="CHAOS_INJECTED"))
    return injected
