from __future__ import annotations

from typing import Any

from app.ai.hybrid.fusion.reasoner import HybridReasoner


def build_hybrid_reasoning(
    *,
    incident_detail: dict[str, Any],
    context: dict[str, Any],
    topology: dict[str, Any],
    forecast: dict[str, Any],
    anomaly_summary: dict[str, Any],
    advisory: dict[str, Any],
    shadow_ai_plan: dict[str, Any],
    retrieved_memories: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    reasoner = HybridReasoner()
    result = reasoner.reason(
        incident_detail=incident_detail,
        context=context,
        cmdb_context=incident_detail.get("cmdb_context") or context.get("cmdb_context"),
        topology=topology,
        forecast=forecast,
        anomaly_summary=anomaly_summary,
        advisory=advisory,
        shadow_ai_plan=shadow_ai_plan,
        retrieved_memories=retrieved_memories or context.get("retrieved_memories") or [],
    )
    result["status"] = "shadow"
    return result
