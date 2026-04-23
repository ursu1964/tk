from __future__ import annotations

from app.ai.compliance import build_audit_record, evaluate_policy_rules, persist_audit_record
from typing import Any

from app.ai.orchestration.orchestrator import orchestrate
from app.ai.rl.inference import select_action
from app.ai.swarm.swarm_runner import run_swarm


ACTION_SPACE = [
    "restart_service",
    "scale_resource",
    "reroute_traffic",
    "escalate",
    "ignore",
    "group_with_cluster",
]


def _normalize_action(action: str) -> str:
    normalized = str(action).strip()
    if normalized.startswith("rl:"):
        try:
            index = int(normalized.split(":", 1)[1])
            return ACTION_SPACE[index % len(ACTION_SPACE)]
        except Exception:
            return "do_nothing"
    if normalized in {"scale_up", "scale_cluster"}:
        return "scale_resource"
    if normalized in {"restart_db", "restart_service"}:
        return "restart_service"
    if normalized in {"failover", "reroute"}:
        return "reroute_traffic"
    if normalized in {"esc", "escalate_oncall"}:
        return "escalate"
    if normalized in ACTION_SPACE:
        return normalized
    return "do_nothing"


def _score_candidate(action: str, source: str, confidence: float) -> float:
    source_bonus = {"rl": 0.08, "swarm": 0.12, "plan": 0.05}.get(source, 0.0)
    return round(min(1.0, max(0.0, confidence + source_bonus)), 4)


def decide(context: dict[str, Any], plan: dict[str, Any], *, model=None, agents=None, db=None) -> dict[str, Any]:
    mode = orchestrate(context)
    agents = agents or []
    plan_action = _normalize_action(str(plan.get("preferred_action") or "do_nothing"))
    alternatives = [plan_action]
    candidates: list[dict[str, Any]] = [
        {"action": plan_action, "source": "plan", "confidence": float(plan.get("confidence", 0.0) or 0.0)},
    ]

    if mode == "swarm" and agents:
        swarm_result = run_swarm(context, agents)
        swarm_action = _normalize_action(str(swarm_result.get("action", plan_action)))
        alternatives.append(swarm_action)
        candidates.append(
            {
                "action": swarm_action,
                "source": "swarm",
                "confidence": float(swarm_result.get("confidence", 0.0) or 0.0),
            }
        )
    elif mode == "rl" and model is not None:
        rl_action = _normalize_action(f"rl:{select_action(model, context)}")
        alternatives.append(rl_action)
        candidates.append(
            {
                "action": rl_action,
                "source": "rl",
                "confidence": float(plan.get("confidence", 0.0) or 0.0),
            }
        )

    business_rules = evaluate_policy_rules(context, plan_action)
    if business_rules["decision"] == "require_approval":
        candidates.append(
            {
                "action": plan_action,
                "source": "policy",
                "confidence": 0.6,
            }
        )

    final = max(candidates, key=lambda item: _score_candidate(item["action"], item["source"], float(item["confidence"] or 0.0)))
    chosen_action = _normalize_action(final["action"])
    compliance = {
        "policy_id": business_rules["policy_id"],
        "decision": business_rules["decision"],
        "severity": business_rules["severity"],
        "enforcement_mode": business_rules["enforcement_mode"],
        "rules_applied": business_rules["applied_rules"],
        "reason": business_rules["reason"],
    }
    confidence = float(final["confidence"] or 0.0)
    advisory_only = bool(plan.get("advisory_only", True) or compliance["decision"] != "allow")
    approval_required = bool(plan.get("approval_required", False) or compliance["decision"] == "require_approval")
    decision = {
        "mode": mode,
        "action": chosen_action,
        "confidence": confidence,
        "advisory_only": advisory_only,
        "approval_required": approval_required,
        "reason": plan.get("reason", ""),
        "alternatives": list(dict.fromkeys(alternatives)),
        "policy": compliance,
        "fusion": {
            "candidates": candidates,
            "selected": final,
        },
    }

    if db is not None:
        audit_record = build_audit_record(
            incident_id=str(context.get("incident_id") or context.get("analysis_id") or "unknown"),
            action=chosen_action,
            alternatives=decision["alternatives"],
            confidence=confidence,
            context=context,
            policy=compliance,
            chosen_action=chosen_action,
            trace_id=str(context.get("trace_id") or context.get("request_id") or ""),
            correlation_id=str(context.get("correlation_id") or ""),
        )
        decision["audit"] = persist_audit_record(db, audit_record=audit_record)
        decision["audit_record"] = audit_record

    return decision
