from __future__ import annotations

from app.digital_twin.integration.anomaly_detector import detect_swarm_anomalies


class SwarmAdapter:
    def __init__(self, agents) -> None:
        self.agents = agents

    def run(self, state):
        decisions = []
        for agent in self.agents:
            perception = agent.perceive(state.snapshot())
            decision = agent.decide(perception)
            decisions.append(decision)
        anomalies = detect_swarm_anomalies(decisions)
        return {
            "decisions": decisions,
            "consensus": anomalies["consensus"],
            "majority_action": anomalies["majority_action"],
            "conflict_score": anomalies["conflict_score"],
            "anomaly_score": anomalies["anomaly_score"],
            "advisory_only": anomalies["advisory_only"],
        }
