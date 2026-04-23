from __future__ import annotations

from datetime import datetime, timezone

from app.marl.inference.action_ranker import rank_actions


def build_recommendations(*, state: dict, policy_version_id: str, scenario_id: str | None = None, analysis_id: str | None = None) -> list[dict]:
    actions = rank_actions(state, _candidate_actions(state))
    recommendations: list[dict] = []
    for action in actions:
        target = action.get("target_node_id", "unknown")
        recommendations.append(
            {
                "policy_version_id": policy_version_id,
                "analysis_id": analysis_id,
                "scenario_id": scenario_id,
                "target_node_id": target,
                "proposed_action": action["action_type"],
                "rationale": {
                    "score": action["score"],
                    "chaos": float(state.get("global", {}).get("chaos_score", 0.0)),
                    "pressure": float(state.get("global", {}).get("forecast_pressure", 0.0)),
                },
                "risk_level": "high" if action["score"] >= 0.75 else "medium" if action["score"] >= 0.4 else "low",
                "status": "ready",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "score": action["score"],
            }
        )
    return recommendations


def _candidate_actions(state: dict) -> list[dict]:
    nodes = state.get("nodes", {})
    target = max(nodes.items(), key=lambda item: float(item[1].get("chaos_score", 0.0)))[0] if nodes else "unknown"
    return [
        {"action_type": "RECOMMEND_RESOLUTION_ORDER", "target_node_id": target, "target_scope": "service", "parameters": {}},
        {"action_type": "RUN_DEEP_ANALYSIS", "target_node_id": target, "target_scope": "analysis", "parameters": {}},
        {"action_type": "SIMULATE_FIX_ORDER", "target_node_id": target, "target_scope": "simulation", "parameters": {}},
        {"action_type": "RECOMMEND_CHANGE_FREEZE", "target_node_id": target, "target_scope": "environment", "parameters": {}},
        {"action_type": "RECOMMEND_SCALE_WORKERS", "target_node_id": target, "target_scope": "workers", "parameters": {}},
        {"action_type": "DO_NOTHING", "target_node_id": "none", "target_scope": "system", "parameters": {}},
    ]

