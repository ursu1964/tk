from __future__ import annotations

from app.digital_twin.engine.twin_engine import TwinEngine
from app.digital_twin.engine.state import TwinState
from app.digital_twin.integration.swarm_adapter import SwarmAdapter
from app.mlops.governance.policies import model_policy
from app.mlops.promotion.promotion_engine import promote_model


class ConflictingAgent:
    def __init__(self, decision: str) -> None:
        self._decision = decision

    def perceive(self, state):
        return state

    def decide(self, context):
        return self._decision


class DummyPipeline:
    def run(self, state):
        return {"entropy": state.entropy, "incident_count": len(state.incidents)}


class DummyMarl:
    def decide(self, state_vector):
        return "resolve_root"


class DummyChaos:
    def apply(self, state):
        state.entropy += 0.1


class DummyGenerator:
    def generate(self):
        return {"type": "incident", "severity": 3, "target": "server-1"}


def test_swarm_adapter_returns_advisory_only_on_conflict():
    state = TwinState()
    swarm = SwarmAdapter([ConflictingAgent("signal_unstable"), ConflictingAgent("stable")])

    result = swarm.run(state)

    assert result["consensus"] is None
    assert result["conflict_score"] == 0.5
    assert result["advisory_only"] is True


def test_twin_engine_ignores_swarm_actions_when_advisory_only():
    state = TwinState()
    engine = TwinEngine(
        pipeline=DummyPipeline(),
        marl=DummyMarl(),
        swarm=type("Swarm", (), {"run": lambda self, s: {"decisions": ["signal_unstable", "stable"], "advisory_only": True}})(),
        chaos=DummyChaos(),
        generator=DummyGenerator(),
    )

    result = engine.step(state)

    assert result["swarm_actions"]["advisory_only"] is True
    assert round(state.entropy, 2) == 0.08


def test_promotion_rejects_drifted_model():
    class DummyModel:
        environment = "local"
        drift_score = 0.5

    assert model_policy(DummyModel())["degraded"] is True
    assert promote_model(DummyModel(), {"mae": 1.0, "missed_spikes": 0}) == "REJECTED"
