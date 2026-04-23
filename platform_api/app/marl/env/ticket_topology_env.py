from __future__ import annotations

from app.marl.env.reward import compute_reward


class TicketTopologyEnv:
    def __init__(self, graph_engine=None, chaos_engine=None, cascade_engine=None, scenario_adapter=None) -> None:
        self.graph_engine = graph_engine
        self.chaos_engine = chaos_engine
        self.cascade_engine = cascade_engine
        self.scenario_adapter = scenario_adapter
        self.state: dict | None = None

    def reset(self, scenario: dict | None = None) -> dict:
        if self.scenario_adapter and hasattr(self.scenario_adapter, "load_scenario"):
            self.state = self.scenario_adapter.load_scenario(scenario, fallback_state={})
        else:
            self.state = scenario or {}
        return self.observe()

    def observe(self) -> dict:
        return self.state or {}

    def step(self, joint_actions: list[dict]) -> tuple[dict, float, bool, dict]:
        before = self.observe()
        if self.cascade_engine and hasattr(self.cascade_engine, "apply_actions"):
            after = self.cascade_engine.apply_actions(before, joint_actions)
        else:
            after = dict(before)
        reward = compute_reward(before, after, joint_actions)
        self.state = after
        done = bool(after.get("terminated", False))
        return after, reward, done, {"action_count": len(joint_actions)}
