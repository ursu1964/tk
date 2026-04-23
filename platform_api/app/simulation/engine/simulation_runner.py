from __future__ import annotations

from dataclasses import asdict

from app.simulation.chaos.chaos_injector import inject_chaos
from app.simulation.core.state import ApplicationEntity, IncidentEntity, ServerEntity, ServiceEntity, SystemState
from app.simulation.engine.event_propagation import propagate_failures
from app.simulation.integration.ml_feedback import build_ml_feedback
from app.simulation.integration.runbook_feedback import evaluate_runbook_effectiveness
from app.simulation.scenarios.failure_scenarios import scenario_dependency_break
from app.simulation.scenarios.incident_scenarios import scenario_degradation, scenario_event_storm, scenario_p1_outage
from app.simulation.scenarios.load_scenarios import scenario_load_spike
from app.simulation.evaluation.policy_tester import test_policy
from app.simulation.evaluation.outcome_metrics import evaluate_outcomes


def build_default_state() -> SystemState:
    state = SystemState(
        services=[
            ServiceEntity(name="api", health=0.95, load=0.2),
            ServiceEntity(name="workers", health=0.9, load=0.25),
            ServiceEntity(name="db", health=0.97, load=0.18),
        ],
        servers=[
            ServerEntity(name="srv-a", health=0.95),
            ServerEntity(name="srv-b", health=0.93),
        ],
        applications=[
            ApplicationEntity(name="frontend", health=0.95),
            ApplicationEntity(name="backend", health=0.93),
        ],
    )
    state.dependency_graph.add_dependency("api", "workers")
    state.dependency_graph.add_dependency("workers", "db")
    state.dependency_graph.add_dependency("frontend", "api")
    state.metrics = {"pressure": 20, "sla_breaches": 0, "chaos_score": 0.1}
    return state


def _apply_scenario(state: SystemState, scenario_code: str, chaos_intensity: float) -> None:
    if scenario_code == "p1_outage":
        scenario_p1_outage(state)
    elif scenario_code == "degradation":
        scenario_degradation(state)
    elif scenario_code == "event_storm":
        scenario_event_storm(state)
    elif scenario_code == "dependency_break":
        scenario_dependency_break(state)
    elif scenario_code == "load_spike":
        scenario_load_spike(state, intensity=chaos_intensity)


def run_simulation(
    *,
    initial_state: SystemState | None = None,
    steps: int = 100,
    scenario_code: str = "degradation",
    chaos_intensity: float = 0.5,
    policy=None,
) -> dict:
    state = initial_state or build_default_state()
    history: list[dict] = []

    for _step in range(steps):
        _apply_scenario(state, scenario_code, chaos_intensity)
        inject_chaos(state, intensity=chaos_intensity)
        propagate_failures(state)

        for incident in state.incidents:
            incident.age += 1

        pressure = sum(1 for service in state.services if service.health < 0.9) * 10 + len(state.incidents) * 4
        sla_breaches = sum(1 for service in state.services if service.health < 0.85)
        chaos_score = min(1.0, round((pressure / 100.0) + (len(state.events) / 120.0), 2))
        state.metrics = {
            "pressure": pressure,
            "sla_breaches": sla_breaches,
            "chaos_score": chaos_score,
        }
        snapshot = state.snapshot()
        history.append(snapshot)

    policy_results = test_policy(policy or (lambda context: []), history)
    outcome_metrics = evaluate_outcomes(policy_results)
    ml_feedback = build_ml_feedback(history)
    runbook_feedback = evaluate_runbook_effectiveness(outcome_metrics)

    return {
        "initial_state": state.snapshot(),
        "history": history,
        "metrics": outcome_metrics,
        "ml_feedback": ml_feedback,
        "runbook_feedback": runbook_feedback,
        "policy_results": policy_results,
    }
