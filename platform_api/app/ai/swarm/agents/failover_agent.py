from __future__ import annotations

from app.ai.swarm.agent_base import SwarmAgent


class FailoverAgent(SwarmAgent):
    def propose(self, context: dict) -> dict:
        return {"action": "failover"}

    def confidence(self, context: dict) -> float:
        chaos = float(context.get("chaos", context.get("chaos_score", 0.0)) or 0.0)
        return 0.85 if chaos > 0.85 else 0.25
