from __future__ import annotations


class SwarmAgent:
    def propose(self, context: dict) -> dict:
        raise NotImplementedError

    def confidence(self, context: dict) -> float:
        return 0.5
