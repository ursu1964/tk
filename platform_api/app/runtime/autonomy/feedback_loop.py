from __future__ import annotations


def build_feedback_record(*, action: str, policy_result: str | None, outcome: dict, context: dict) -> dict:
    return {
        "metric_name": "autonomy.outcome",
        "value": 1 if outcome.get("success", True) else 0,
        "dimension": {
            "action": action,
            "policy_result": policy_result,
            "zone": context.get("zone"),
            "risk": context.get("risk"),
        },
        "details": outcome,
    }
