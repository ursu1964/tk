from __future__ import annotations

from typing import Any


def build_reasoning_prompt(
    *,
    graph_summary: dict[str, Any],
    graph_context: dict[str, Any],
    cmdb_context: dict[str, Any] | None,
    retrieved_memories: list[dict[str, Any]] | None,
    forecast: dict[str, Any],
    anomaly_summary: dict[str, Any],
    advisory: dict[str, Any],
    shadow_ai_plan: dict[str, Any],
) -> dict[str, Any]:
    return {
        "task": "hybrid_reasoning",
        "instructions": [
            "Explain the incident in operator language.",
            "Use topology, anomaly, forecast, and advisory context together.",
            "Use CMDB ownership and blast-radius context when available.",
            "Use similar past cases when they exist and explain whether they support the recommendation.",
            "Stay shadow-only and do not execute actions.",
            "Prefer conservative, replayable recommendations.",
            "Return business_value, safe_alternatives, why_this_matters, and human_approval_required.",
            "Make the business value clear: reduced customer impact, reduced incident volume, faster recovery, or lower manual work.",
        ],
        "context": {
            "dominant_node": graph_summary.get("dominant_node"),
            "dominant_kind": graph_summary.get("dominant_kind"),
            "topology_pressure": graph_summary.get("topology_pressure"),
            "cmdb": {
                "source": (cmdb_context or {}).get("source"),
                "owner_team": (cmdb_context or {}).get("owner_team"),
                "criticality": (cmdb_context or {}).get("criticality"),
                "customer_facing": (cmdb_context or {}).get("customer_facing"),
                "blast_radius": (cmdb_context or {}).get("blast_radius"),
                "business_effect": (cmdb_context or {}).get("business_effect"),
            },
            "graph_attention": graph_context.get("attention", []),
            "retrieved_memories": [
                {
                    "id": memory.get("id"),
                    "context_type": memory.get("context_type"),
                    "incident_id": memory.get("incident_id"),
                    "action": memory.get("action"),
                    "result": memory.get("result"),
                    "summary": memory.get("summary"),
                    "score": memory.get("score"),
                    "source": memory.get("source"),
                    "success": memory.get("success"),
                    "created_at": memory.get("created_at"),
                    "match_reasons": memory.get("match_reasons", []),
                }
                for memory in (retrieved_memories or [])
                if isinstance(memory, dict)
            ],
            "forecast": {
                "trend": forecast.get("trend"),
                "peak": forecast.get("peak"),
                "confidence": forecast.get("confidence"),
            },
            "anomaly": {
                "confidence": anomaly_summary.get("confidence"),
                "risk_band": anomaly_summary.get("risk_band"),
            },
            "advisory": {
                "recommended_action": advisory.get("recommended_action"),
                "risk": advisory.get("risk"),
                "priority_order": advisory.get("priority_order", []),
            },
            "shadow_ai_plan": shadow_ai_plan,
        },
    }
