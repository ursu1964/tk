from __future__ import annotations

from typing import Any


def build_reasoning_prompt(
    *,
    graph_summary: dict[str, Any],
    graph_context: dict[str, Any],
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
            "Stay shadow-only and do not execute actions.",
            "Prefer conservative, replayable recommendations.",
        ],
        "context": {
            "dominant_node": graph_summary.get("dominant_node"),
            "dominant_kind": graph_summary.get("dominant_kind"),
            "graph_attention": graph_context.get("attention", []),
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
