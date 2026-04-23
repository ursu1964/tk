from __future__ import annotations


def validate_evolution(*, outcome: dict, guardrails_ok: bool) -> dict:
    if not guardrails_ok:
        return {"accepted": False, "reason": "guardrails rejected evolution"}

    if float(outcome.get("incident_reduction", 0.0)) <= 0 and float(outcome.get("sla_improvement", 0.0)) <= 0:
        return {"accepted": False, "reason": "no measurable improvement"}

    return {"accepted": True, "reason": "improvement validated"}
