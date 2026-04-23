from __future__ import annotations

from app.services.policy_gateway import PolicyGateway
from app.runtime.autonomy.execution_engine import execute
from app.runtime.autonomy.policy_engine import evaluate_risk


def execute_action(payload: dict) -> dict:
    action = str(payload.get("action", "NOOP"))
    context = dict(payload.get("context", payload))
    risk = evaluate_risk(context)
    policy_gateway = PolicyGateway()

    if risk["risk_level"] == "high" and risk["requires_approval"]:
        return {
            "status": "blocked",
            "action": action,
            "risk": risk,
            "reason": "requires approval",
        }

    db = payload.get("db")
    result = execute(
        action,
        context,
        db=db,
        envelope=policy_gateway.build_envelope(
            action=action,
            context=context,
            approved=bool(payload.get("approved", False)),
            actor=str(payload.get("actor")) if payload.get("actor") else None,
        ),
    )
    return {
        "status": "executed" if result.get("success") else "failed",
        "action": action,
        "risk": risk,
        "result": result,
    }
