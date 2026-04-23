from __future__ import annotations

from app.ai.swarm.agent_base import SwarmAgent


class RestartAgent(SwarmAgent):
    def propose(self, context: dict) -> dict:
        return {"action": "restart_service"}

    def confidence(self, context: dict) -> float:
        return 0.8 if float(context.get("cpu", 0) or 0.0) > 90 else 0.3
