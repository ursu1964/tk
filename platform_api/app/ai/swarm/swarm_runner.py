from __future__ import annotations

from app.ai.swarm.consensus import consensus


def run_swarm(context: dict, agents: list) -> dict:
    proposals = []
    for agent in agents:
        proposal = agent.propose(context)
        proposals.append(
            {
                "action": proposal["action"],
                "confidence": float(agent.confidence(context)),
            }
        )
    return consensus(proposals)
