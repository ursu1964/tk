from __future__ import annotations

import random


class ChaosInjector:
    def apply(self, state) -> None:
        if random.random() < 0.2:
            state.entropy *= 1.3

        if random.random() < 0.1:
            state.incidents.append({"type": "synthetic_failure", "target": "synthetic"})
