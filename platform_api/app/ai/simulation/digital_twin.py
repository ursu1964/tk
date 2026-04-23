from __future__ import annotations

import random


class DigitalTwin:
    def random_state(self) -> dict:
        return {
            "cpu": random.randint(50, 100),
            "incidents": random.randint(1, 10),
            "chaos": round(random.random(), 2),
        }

    def apply_action(self, state: dict, action: int | str) -> tuple[dict, dict]:
        new_state = dict(state)
        if action in (0, "restart", "restart_service"):
            new_state["cpu"] = max(0, int(new_state.get("cpu", 0)) - 30)
        elif action in (1, "scale", "scale_up"):
            new_state["cpu"] = max(0, int(new_state.get("cpu", 0)) - 20)
        elif action in (2, "failover"):
            new_state["cpu"] = max(0, int(new_state.get("cpu", 0)) - 15)

        metrics = {
            "downtime": random.randint(0, 10),
            "cost": random.randint(1, 5),
            "stability_gain": round(random.random(), 4),
            "resolved": int(new_state.get("cpu", 0)) < 70,
        }
        return new_state, metrics
