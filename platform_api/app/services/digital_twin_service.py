from __future__ import annotations

from pathlib import Path
from typing import Any

from app.digital_twin.chaos import ChaosInjector, FailureModels
from app.digital_twin.engine import TwinEngine, TwinSimulator, TwinState
from app.digital_twin.generators import EventGenerator, ScenarioLoader
from app.digital_twin.integration import MARLAdapter, PipelineAdapter, SwarmAdapter
from app.modules.pipeline import PipelineEngine
from app.modules.registry import ModuleRegistry
from app.services.module_registry_service import ModuleRegistryService


class _RuleBasedMarlAgent:
    def choose_action(self, state_vector):
        entropy = float(state_vector[0]) if state_vector else 0.0
        incidents = float(state_vector[1]) if len(state_vector) > 1 else 0.0
        if entropy > 2.0 or incidents > 6:
            return "resolve_root"
        return "observe"


class _SwarmSignalAgent:
    def perceive(self, state):
        return state

    def decide(self, context):
        return "signal_unstable" if float(context.get("entropy", 0.0)) > 2.5 else "stable"


class DigitalTwinService:
    def __init__(self, module_registry: ModuleRegistry | None = None) -> None:
        self.module_registry = module_registry or ModuleRegistry()
        if not self.module_registry.registry:
            self.module_registry.load_modules()
        self.pipeline_engine = PipelineEngine(self.module_registry)
        self.pipeline = PipelineAdapter(self.pipeline_engine)
        self.marl = MARLAdapter(_RuleBasedMarlAgent())
        self.swarm = SwarmAdapter([_SwarmSignalAgent()])
        self.chaos = ChaosInjector()
        self.generator = EventGenerator()
        self.simulator = TwinSimulator(
            TwinEngine(
                pipeline=self.pipeline,
                marl=self.marl,
                swarm=self.swarm,
                chaos=self.chaos,
                generator=self.generator,
            )
        )
        self.failure_models = FailureModels()
        self.scenario_loader = ScenarioLoader()

    def run(self, scenario: str = "db_outage", steps: int = 10) -> dict[str, Any]:
        scenario_path = Path(__file__).resolve().parents[1] / "digital_twin" / "scenarios" / f"{scenario}.json"
        scenario_data = self.scenario_loader.load(scenario_path)
        state = TwinState()
        state.entropy = float(scenario_data.get("initial_state", {}).get("entropy", 0.0))
        state.incidents = [
            {"type": "seed", "severity": 1, "target": scenario_data.get("failure", "seed")}
            for _ in range(int(scenario_data.get("initial_state", {}).get("incident_count", 0)))
        ]

        failure = scenario_data.get("failure")
        if failure == "db_outage":
            self.failure_models.db_outage(state)
        elif failure == "cascading_failure":
            self.failure_models.cascading_failure(state)

        history = self.simulator.run(state, steps=steps)
        metrics = self._metrics(history)
        return {
            "scenario": scenario_data.get("scenario", scenario),
            "history": history,
            "metrics": metrics,
            "final_state": state.snapshot(),
            "modules": self.module_registry.describe(),
        }

    def compare(self, baseline: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
        return {
            "entropy_diff": float(candidate.get("metrics", {}).get("avg_entropy", 0.0))
            - float(baseline.get("metrics", {}).get("avg_entropy", 0.0)),
            "incident_diff": int(candidate.get("final_state", {}).get("incident_count", 0))
            - int(baseline.get("final_state", {}).get("incident_count", 0)),
        }

    def _metrics(self, history: list[dict]) -> dict[str, Any]:
        if not history:
            return {"avg_entropy": 0.0, "max_incidents": 0}
        return {
            "avg_entropy": sum(float(item["entropy"]) for item in history) / len(history),
            "max_incidents": max(int(item["incident_count"]) for item in history),
        }
