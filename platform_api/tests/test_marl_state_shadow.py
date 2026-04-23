from __future__ import annotations

from app.marl.agents.baseline_policy import select_actions
from app.marl.inference.shadow_runner import run_shadow
from app.marl.env.state_builder import build_state


def test_state_builder_is_deterministic_for_topology_input():
    state = build_state(
        observability={"entropy": 0.42, "chaos": 0.8, "latest_pressure": 71.0},
        topology={
            "system_chaos": 0.83,
            "node_centrality": {"payment-api": 0.9},
            "critical_nodes": [
                {"node": "payment-api", "observations": 4, "effective_chaos": 0.88},
            ],
        },
        summary={"ticket_count": 12, "active_incidents": 3, "business_risk": 0.76},
    )

    assert state["global"]["ticket_count"] == 12
    assert state["global"]["chaos_score"] == 0.8
    assert state["nodes"]["payment-api"]["chaos_score"] == 0.88


def test_shadow_runner_returns_baseline_and_marl_actions():
    state = build_state(
        observability={"entropy": 0.35, "chaos": 0.72, "latest_pressure": 66.0},
        topology={
            "system_chaos": 0.74,
            "node_centrality": {"payment-api": 0.8},
            "critical_nodes": [
                {"node": "payment-api", "observations": 5, "effective_chaos": 0.84},
            ],
        },
        summary={"ticket_count": 18, "active_incidents": 5, "business_risk": 0.7},
    )

    baseline = select_actions(state)
    shadow = run_shadow(state=state, policy_version_id="policy-1", analysis_id="analysis-1", scenario_id="scenario-1")

    assert baseline
    assert shadow["baseline_action"] == "DO_NOTHING"
    assert shadow["recommendations"]
    assert shadow["comparison"]["baseline"] == "DO_NOTHING"

