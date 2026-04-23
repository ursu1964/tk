from __future__ import annotations


class MARLAdapter:
    def __init__(self, agent) -> None:
        self.agent = agent

    def decide(self, state_vector):
        return self.agent.choose_action(state_vector)
