from __future__ import annotations


def build_policy_tuning(*, action: str, events: list[dict]) -> dict:
    relevant = [item for item in events if item.get("action") == action]
    if not relevant:
        return {
            "action": action,
            "base_score": 0.5,
            "tuned_score": 0.5,
            "tuning_factor": 1.0,
            "success_rate": 0.0,
            "evidence_count": 0,
        }

    successes = 0
    risk_penalty = 0.0
    for item in relevant:
        details = item.get("details", {})
        outcome = details.get("outcome", {})
        if outcome.get("success", False):
            successes += 1
        if item.get("risk") == "high":
            risk_penalty += 0.1

    success_rate = successes / len(relevant)
    base_score = 0.5 + (success_rate * 0.3)
    tuned_score = min(1.0, max(0.0, base_score - risk_penalty))
    tuning_factor = round(0.85 + (success_rate * 0.25) - risk_penalty, 2)

    return {
        "action": action,
        "base_score": round(base_score, 2),
        "tuned_score": round(tuned_score, 2),
        "tuning_factor": tuning_factor,
        "success_rate": round(success_rate, 2),
        "evidence_count": len(relevant),
    }
