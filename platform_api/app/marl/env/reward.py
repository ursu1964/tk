from __future__ import annotations

from typing import Any


def _safe_num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def compute_reward(before: dict, after: dict, actions: list[dict]) -> float:
    before_global = before.get("global", {})
    after_global = after.get("global", {})

    before_chaos = _safe_num(before_global.get("chaos_score"))
    after_chaos = _safe_num(after_global.get("chaos_score"), before_chaos)
    before_risk = _safe_num(before_global.get("business_risk"))
    after_risk = _safe_num(after_global.get("business_risk"), before_risk)
    before_incidents = _safe_num(before_global.get("active_incidents"))
    after_incidents = _safe_num(after_global.get("active_incidents"), before_incidents)
    before_entropy = _safe_num(before_global.get("entropy"))
    after_entropy = _safe_num(after_global.get("entropy"), before_entropy)

    unsafe_penalty = 1.0 if after.get("policy_violation") else 0.0
    contradictory_penalty = 1.0 if after.get("contradictory_recommendation") else 0.0
    noise_penalty = 0.2 * len([action for action in actions if action.get("action_type") != "DO_NOTHING"])

    return (
        3.0 * (before_chaos - after_chaos)
        + 2.5 * (before_risk - after_risk)
        + 2.0 * (before_incidents - after_incidents)
        + 1.5 * (before_entropy - after_entropy)
        - 2.0 * unsafe_penalty
        - 1.0 * contradictory_penalty
        - noise_penalty
    )
