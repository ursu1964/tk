from __future__ import annotations

from app.domain.autonomy.action_ranker import rank_actions
from app.runtime.autonomy.action_registry import ACTIONS
from app.runtime.autonomy.decision_engine import decide
from app.services.policy_gateway import PolicyGateway


def build_decision_preview(
    context: dict,
    *,
    policy_gateway: PolicyGateway | None = None,
    candidate_actions: list[str] | None = None,
) -> dict:
    gateway = policy_gateway or PolicyGateway()
    actions = candidate_actions or decide(context)
    ranked_actions = rank_actions(
        actions=actions,
        context=context,
        forecast={
            "peak": context.get("ml_forecast_peak", 0),
            "next_pressure": context.get("ml_forecast_next_pressure", 0),
        },
    )

    decisions: list[dict] = []
    pending_approvals: list[dict] = []
    blocked: list[dict] = []

    for item in ranked_actions:
        action = item["action"]
        action_meta = ACTIONS.get(action, {"type": "job", "risk": "low", "label": action, "rollback_capable": False})
        allowed_actions = set(context.get("tenant_config", {}).get("allowed_actions", []))
        decision_context = context
        policy_override = None
        if allowed_actions and action not in allowed_actions:
            decision_context = {**context, "policy_override": "tenant_block"}
            policy_override = "TENANT_BLOCKED"

        decision = gateway.evaluate(action=action, context=decision_context)
        if decision.policy_result is True:
            status = "approved"
        elif decision.policy_result == "REQUIRES_APPROVAL":
            status = "requires_approval"
            pending_approvals.append(
                {
                    "action": action,
                    "risk": action_meta["risk"],
                    "status": status,
                    "reason": decision.reason,
                }
            )
        else:
            status = "blocked"
            blocked.append(
                {
                    "action": action,
                    "risk": action_meta["risk"],
                    "status": status,
                    "reason": decision.reason,
                }
            )

        decisions.append(
            {
                "action": action,
                "label": action_meta["label"],
                "type": action_meta["type"],
                "risk": action_meta["risk"],
                "rollback_capable": bool(action_meta.get("rollback_capable", False)),
                "status": status,
                "rank": item["rank"],
                "score": item["score"],
                "policy_result": "ALLOW" if decision.policy_result is True else decision.policy_result,
                "reason": decision.reason,
                "action_spec": gateway.build_spec(action=action).model_dump(),
                "action_decision": decision.model_dump(),
                "policy_override": policy_override,
            }
        )

    summary = [
        f"Zone {context.get('zone', 'UNKNOWN')} with chaos score {context.get('chaos_score', 0)}.",
        f"Top ranked action: {decisions[0]['label']} (score {decisions[0]['score']})." if decisions else "No actions ranked.",
        f"{len(pending_approvals)} action(s) require approval.",
        f"{len(blocked)} action(s) were blocked by policy.",
    ]
    retrieved_memories = context.get("retrieved_memories") or []
    if isinstance(retrieved_memories, list) and retrieved_memories:
        similar_cases = [memory for memory in retrieved_memories if isinstance(memory, dict)]
        summary.insert(2, f"Retrieved {len(similar_cases)} similar past case(s) to guide the decision.")

    return {
        "context": context,
        "decisions": decisions,
        "pending_approvals": pending_approvals,
        "blocked": blocked,
        "summary": summary,
    }
