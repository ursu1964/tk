from __future__ import annotations

import random


class EventGenerator:
    def generate(self) -> dict:
        return {
            "type": "incident",
            "severity": random.randint(1, 5),
            "target": f"server-{random.randint(1, 100)}",
        }
