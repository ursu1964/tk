from __future__ import annotations

from app.digital_twin.engine.state import TwinState
from app.digital_twin.integration import evaluate, inject_chaos, replay, run_scenario, simulate_action, validate_decision


def test_validate_decision_blocks_high_latency() -> None:
    result = validate_decision(
        {
            "metrics": {"latency": 260.0, "error_rate": 0.15},
            "incidents": [{"id": "INC-1"}],
        },
        {"action": "monitor"},
    )

    assert result["approved"] is False
    assert result["mode"] == "blocked"


def test_twin_scenario_and_chaos_helpers() -> None:
    state = TwinState()
    state.metrics = {"latency": 100.0, "error_rate": 0.05, "cpu": 80.0}
    state.incidents = [{"id": "INC-1"}]

    simulated = simulate_action(state, "scale_resource")
    assert simulated.metrics["latency"] < state.metrics["latency"]

    chaotic = inject_chaos(state)
    assert chaotic.metrics["latency"] > state.metrics["latency"]
    assert evaluate(chaotic)["sla_breach"] in {True, False}

    timeline = replay("INC-1", [{"event": "seed"}, {"event": "update"}])
    assert timeline.incidents

    results = run_scenario(state, ["restart_service", "scale_resource"])
    assert len(results) == 2
