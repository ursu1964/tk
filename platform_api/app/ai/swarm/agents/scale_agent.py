from __future__ import annotations

from app.ai.swarm.agent_base import SwarmAgent


class ScaleAgent(SwarmAgent):
    def propose(self, context: dict) -> dict:
        return {"action": "scale_up"}

    def confidence(self, context: dict) -> float:
        return 0.75 if float(context.get("cpu", 0) or 0.0) > 80 else 0.4
