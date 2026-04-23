from __future__ import annotations


class TwinEngine:
    def __init__(self, pipeline, marl, swarm, chaos, generator) -> None:
        self.pipeline = pipeline
        self.marl = marl
        self.swarm = swarm
        self.chaos = chaos
        self.generator = generator

    def step(self, state):
        event = self.generator.generate()
        state.incidents.append(event)

        self.chaos.apply(state)

        analysis = self.pipeline.run(state)

        state_vector = [state.entropy, len(state.incidents)]
        marl_action = self.marl.decide(state_vector)
        swarm_result = self.swarm.run(state)
        self.apply_actions(state, marl_action, swarm_result)

        state.time += 1
        return {
            "analysis": analysis,
            "marl_action": marl_action,
            "swarm_actions": swarm_result,
            "snapshot": state.snapshot(),
        }

    def apply_actions(self, state, marl_action, swarm_actions):
        if marl_action == "resolve_root":
            state.entropy *= 0.8

        if isinstance(swarm_actions, dict) and swarm_actions.get("advisory_only"):
            return

        swarm_decisions = swarm_actions.get("decisions", []) if isinstance(swarm_actions, dict) else swarm_actions
        if "signal_unstable" in swarm_decisions:
            state.entropy *= 1.1
