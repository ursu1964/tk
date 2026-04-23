from __future__ import annotations

from app.ai import DigitalTwin, IncidentEnv, plan_pipeline
from app.ai.orchestration.orchestrator import orchestrate
from app.ai.safety.gating import gate
from app.ai.safety.shadow_mode import shadow_execute
from app.ai.swarm.agents.failover_agent import FailoverAgent
from app.ai.swarm.agents.restart_agent import RestartAgent
from app.ai.swarm.agents.scale_agent import ScaleAgent
from app.ai.swarm.swarm_runner import run_swarm
from app.ai.rl.train import train


def test_orchestrator_selects_modes():
    assert orchestrate({"chaos": 0.9, "priority": 5}) == "swarm"
    assert orchestrate({"chaos": 0.1, "priority": 1}) == "rl"
    assert orchestrate({"chaos": 0.1, "priority": 3}) == "rule"


def test_swarm_consensus_and_shadow_plan():
    agents = [RestartAgent(), ScaleAgent(), FailoverAgent()]
    result = run_swarm({"cpu": 95, "chaos": 0.2}, agents)
    assert result["action"] in {"restart_service", "scale_up", "failover"}
    assert "advisory_only" in result
    plan = plan_pipeline({"cpu": 95, "chaos": 0.9, "shadow_mode": True}, agents=agents)
    assert plan["status"] in {"shadow", "blocked"}
    assert "shadow" in plan


def test_shadow_and_gate_are_non_destructive():
    assert shadow_execute("restart_service")["status"] == "simulated"
    assert gate("restart_service", "high") is False
    assert gate("restart_service", "high", approved=True) is True


def test_rl_env_and_train_run():
    twin = DigitalTwin()
    env = IncidentEnv(twin)
    result = train(env, episodes=1)
    assert result["episodes"] == 1
    assert result["history"][0]["steps"] >= 1
