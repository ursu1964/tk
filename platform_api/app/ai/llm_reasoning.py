from __future__ import annotations

from typing import Any

from app.ai.hybrid.llm.reasoning_engine import SemanticReasoner


def run_reasoning(context: dict[str, Any], graph_state: dict[str, Any]) -> dict[str, Any]:
    dominant_node = graph_state.get("summary", {}).get("dominant_node")
    dominant_kind = next((node.get("kind") for node in graph_state.get("node_embeddings", []) if node.get("node_id") == dominant_node), None)
    chaos_score = float(context.get("chaos_score", 0.0) or 0.0)
    pressure = float(context.get("pressure", 0.0) or 0.0)
    forecast = {
        "trend": "increasing" if chaos_score >= 0.5 else "decreasing",
        "peak": pressure,
        "confidence": max(0.5, min(0.95, 0.82 - chaos_score * 0.15)),
    }
    anomaly_summary = {
        "confidence": max(0.35, min(0.95, 1.0 - chaos_score * 0.5)),
        "risk_band": "high" if chaos_score > 0.75 else "medium" if chaos_score > 0.45 else "low",
    }
    advisory = {
        "recommended_action": "Observe and validate",
        "risk": "high" if chaos_score > 0.75 else "medium" if chaos_score > 0.45 else "low",
        "priority_order": [str(context.get("incident_id") or "unknown")],
    }
    shadow_ai_plan = {
        "action": "do_nothing" if chaos_score < 0.6 else "restart_service",
        "root_node": dominant_node,
        "advisory_only": True,
        "reason": "shadow reasoning only",
    }
    prompt = {
        "context": {
            "dominant_node": dominant_node,
            "dominant_kind": dominant_kind,
            "forecast": forecast,
            "anomaly": anomaly_summary,
            "advisory": advisory,
            "shadow_ai_plan": shadow_ai_plan,
        }
    }
    return SemanticReasoner().reason(prompt)
