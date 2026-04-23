from __future__ import annotations


class IncidentEnv:
    def __init__(self, simulator) -> None:
        self.simulator = simulator
        self.state = None

    def reset(self):
        self.state = self.simulator.random_state()
        return self.state

    def step(self, action):
        next_state, metrics = self.simulator.apply_action(self.state, action)
        reward = self.compute_reward(metrics)
        done = bool(metrics.get("resolved"))
        self.state = next_state
        return next_state, reward, done, metrics

    def compute_reward(self, metrics):
        return (
            -float(metrics.get("downtime", 0) or 0.0)
            -float(metrics.get("cost", 0) or 0.0)
            +float(metrics.get("stability_gain", 0) or 0.0)
        )
