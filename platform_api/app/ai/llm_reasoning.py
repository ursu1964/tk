from __future__ import annotations

from typing import Any

from app.ai.hybrid.llm.reasoning_engine import SemanticReasoner


def run_reasoning(context: dict[str, Any], graph_state: dict[str, Any]) -> dict[str, Any]:
    dominant_node = graph_state.get("summary", {}).get("dominant_node")
    dominant_kind = next((node.get("kind") for node in graph_state.get("node_embeddings", []) if node.get("node_id") == dominant_node), None)
    chaos_score = float(context.get("chaos_score", 0.0) or 0.0)
    pressure = float(context.get("pressure", 0.0) or 0.0)
    retrieved_memories = context.get("retrieved_memories") or []
    memory_count = len([memory for memory in retrieved_memories if isinstance(memory, dict)])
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
        "reason": "shadow reasoning only" if memory_count == 0 else f"shadow reasoning only, guided by {memory_count} similar memory case(s)",
    }
    prompt = {
        "context": {
            "dominant_node": dominant_node,
            "dominant_kind": dominant_kind,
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
                for memory in retrieved_memories
                if isinstance(memory, dict)
            ],
            "forecast": forecast,
            "anomaly": anomaly_summary,
            "advisory": advisory,
            "shadow_ai_plan": shadow_ai_plan,
        }
    }
    return SemanticReasoner().reason(prompt)
