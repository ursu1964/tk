from __future__ import annotations

from typing import Any

from app.domain.autonomy.action_contracts import ExecutionEnvelope
from app.runtime.autonomy.execution_engine import execute as runtime_execute
from app.ai.safety.shadow_mode import shadow_execute


def _map_action(action: str) -> str:
    normalized = action.lower().strip()
    if "scale" in normalized:
        return "SCALE_ANALYTICS_WORKERS"
    if "freeze" in normalized:
        return "CHANGE_FREEZE"
    if "alert" in normalized or "oncall" in normalized:
        return "ESCALATE_ONCALL"
    if "analysis" in normalized:
        return "DEEP_ANALYSIS"
    return "DEEP_ANALYSIS"


def execute(action: str, context: dict[str, Any], *, db=None) -> dict[str, Any]:
    mapped_action = _map_action(action)
    envelope = ExecutionEnvelope(
        action=mapped_action,
        type="autonomy",
        source_module="autonomy",
        allowed=False,
        requires_approval=True,
        approved=False,
        reason="shadow-first cognitive pipeline",
        context=dict(context),
        policy_context={"shadow_mode": True},
    )
    shadow_result = shadow_execute({"action": action, "mapped_action": mapped_action, "context": context})
    live_result = runtime_execute(mapped_action, context, db=db, envelope=envelope)
    return {
        "requested_action": action,
        "mapped_action": mapped_action,
        "shadow": shadow_result,
        "live": live_result,
        "status": "shadow",
        "allowed": False,
        "reason": "shadow-first execution; live action remains gated",
    }
