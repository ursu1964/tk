from __future__ import annotations

import os

os.environ.setdefault("APP_ENV", "test")

from app.simulation.chaos import chaos_injector
from app.simulation.engine import event_propagation
from app.simulation.engine.event_propagation import create_incident
from app.simulation.engine.simulation_runner import build_default_state, run_simulation
from app.simulation.scenarios import load_scenarios


def test_simulation_exposes_chaos_propagation_and_load_signals(monkeypatch):
    monkeypatch.setattr(load_scenarios.random, "random", lambda: 0.0)
    monkeypatch.setattr(chaos_injector.random, "random", lambda: 0.0)
    monkeypatch.setattr(event_propagation.random, "random", lambda: 0.0)

    state = build_default_state()
    create_incident(state, priority=1, affected_service="api", severity="critical")

    result = run_simulation(initial_state=state, steps=1, scenario_code="load_spike", chaos_intensity=1.0)

    history = result["history"]
    final_state = history[-1]
    event_codes = {event["code"] for event in final_state["events"]}
    incident_services = {incident["service"] for incident in final_state["incidents"]}

    assert len(history) == 1
    assert final_state["metrics"]["pressure"] >= 20
    assert final_state["metrics"]["chaos_score"] >= 0.1
    assert event_codes.issuperset({"LOAD_SPIKE", "CHAOS_INJECTED"})
    assert {"api", "workers"}.issubset(incident_services)
    assert result["metrics"]["peak"] >= 2
    assert result["ml_feedback"] == [float(len(final_state["incidents"]))]
    assert result["runbook_feedback"]["effective"] is False
