from __future__ import annotations

from app.digital_twin.chaos.chaos_injector import ChaosInjector
from app.digital_twin.engine.simulator import TwinSimulator
from app.digital_twin.engine.state import TwinState
from app.digital_twin.engine.twin_engine import TwinEngine
from app.digital_twin.evaluation.comparator import TwinComparator
from app.digital_twin.evaluation.metrics import Metrics


class DummyGenerator:
    def generate(self):
        return {"type": "incident", "severity": 3, "target": "server-1"}


class DummyChaos:
    def apply(self, state):
        state.entropy += 0.1


class DummyMarl:
    def decide(self, state_vector):
        return "resolve_root"


class DummyAgent:
    def perceive(self, state):
        return state

    def decide(self, context):
        return "signal_unstable" if context["entropy"] > 1 else "stable"


class DummyPipeline:
    def run(self, state):
        return {"entropy": state.entropy, "incident_count": len(state.incidents)}


def test_twin_engine_and_simulator_run():
    state = TwinState()
    engine = TwinEngine(
        pipeline=DummyPipeline(),
        marl=DummyMarl(),
        swarm=type("Swarm", (), {"run": lambda self, s: [DummyAgent().decide(DummyAgent().perceive(s.snapshot()))]})(),
        chaos=DummyChaos(),
        generator=DummyGenerator(),
    )
    simulator = TwinSimulator(engine)

    history = simulator.run(state, steps=5)

    assert len(history) == 5
    assert state.time == 5
    assert state.entropy >= 0


def test_comparator_and_metrics_work():
    comparator = TwinComparator()
    metrics = Metrics()
    baseline = {"entropy": 2.0, "incident_count": 5}
    ai = {"entropy": 1.4, "incident_count": 3}

    delta = comparator.compare(ai, baseline)
    summary = metrics.compute([baseline, ai])

    assert delta["entropy_diff"] < 0
    assert summary["max_incidents"] == 5
