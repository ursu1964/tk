from __future__ import annotations


def safety_check(context: dict, decision: dict) -> dict:
    environment = str(context.get("environment") or "dev")
    priority = int(context.get("priority") or 3)
    confidence = float(decision.get("confidence", 0.0) or 0.0)

    if environment == "prod" and priority == 1:
        return {
            "allowed": False,
            "mode": "manual_required",
            "reason": "production P1 incidents require manual approval",
        }

    if confidence < 0.75:
        return {
            "allowed": False,
            "mode": "low_confidence",
            "reason": "decision confidence below autonomous threshold",
        }

    return {
        "allowed": True,
        "mode": "auto",
        "reason": "safe for controlled execution",
    }
