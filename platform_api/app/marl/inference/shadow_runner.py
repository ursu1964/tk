from __future__ import annotations

from app.marl.inference.recommendation_builder import build_recommendations


def run_shadow(*, state: dict, policy_version_id: str, analysis_id: str | None = None, scenario_id: str | None = None) -> dict:
    recommendations = build_recommendations(
        state=state,
        policy_version_id=policy_version_id,
        analysis_id=analysis_id,
        scenario_id=scenario_id,
    )
    baseline = "DO_NOTHING"
    marl_action = recommendations[0]["proposed_action"] if recommendations else "DO_NOTHING"
    return {
        "baseline_action": baseline,
        "marl_action": marl_action,
        "recommendations": recommendations,
        "comparison": {
            "baseline": baseline,
            "marl": marl_action,
            "delta": recommendations[0]["score"] if recommendations else 0.0,
        },
    }

