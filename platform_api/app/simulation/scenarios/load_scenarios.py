from __future__ import annotations

import random

from app.simulation.core.state import EventEntity, SystemState


def scenario_load_spike(state: SystemState, intensity: float = 0.5) -> None:
    for service in state.services:
        if random.random() < intensity:
            service.load = min(1.0, service.load + 0.3)
            state.events.append(EventEntity(source=service.name, severity="medium", code="LOAD_SPIKE"))
