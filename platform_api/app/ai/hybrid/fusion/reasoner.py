from __future__ import annotations

from typing import Any

from app.ai.hybrid.graph_transformer.encoder import encode_graph_context
from app.ai.hybrid.graph_transformer.model import GraphTransformer
from app.ai.hybrid.llm.prompt_builder import build_reasoning_prompt
from app.ai.hybrid.llm.reasoning_engine import SemanticReasoner


class HybridReasoner:
    def __init__(
        self,
        *,
        graph_transformer: GraphTransformer | None = None,
        semantic_reasoner: SemanticReasoner | None = None,
    ) -> None:
        self.graph_transformer = graph_transformer or GraphTransformer()
        self.semantic_reasoner = semantic_reasoner or SemanticReasoner()

    def reason(
        self,
        *,
        incident_detail: dict[str, Any],
        context: dict[str, Any],
        cmdb_context: dict[str, Any] | None = None,
        retrieved_memories: list[dict[str, Any]] | None = None,
        topology: dict[str, Any],
        forecast: dict[str, Any],
        anomaly_summary: dict[str, Any],
        advisory: dict[str, Any],
        shadow_ai_plan: dict[str, Any],
    ) -> dict[str, Any]:
        graph_context = encode_graph_context(
            topology=topology,
            context={**incident_detail, **context},
            forecast=forecast,
            anomaly_summary=anomaly_summary,
        )
        graph_summary = self.graph_transformer.encode(graph_context)
        summary = dict(graph_summary["summary"])
        node_count = float(graph_context.get("node_count") or 0.0)
        edge_count = float(graph_context.get("edge_count") or 0.0)
        summary["topology_pressure"] = round(min(1.0, edge_count / max(node_count, 1.0)), 4)
        prompt = build_reasoning_prompt(
            graph_summary=summary,
            graph_context=graph_context,
            cmdb_context=cmdb_context,
            retrieved_memories=retrieved_memories or context.get("retrieved_memories") or [],
            forecast=forecast,
            anomaly_summary=anomaly_summary,
            advisory=advisory,
            shadow_ai_plan=shadow_ai_plan,
        )
        semantic = self.semantic_reasoner.reason(prompt)
        business_value = semantic.get("business_value")
        safe_alternatives = semantic.get("safe_alternatives") or semantic.get("alternatives", [])
        why_this_matters = semantic.get("why_this_matters")
        human_approval_required = bool(semantic.get("human_approval_required", semantic.get("approval_required", False)))
        cmdb_source = semantic.get("cmdb_source")
        return {
            "mode": "shadow",
            "graph": graph_context,
            "graph_summary": summary,
            "semantic": semantic,
            "recommendation": {
                "action": semantic["recommended_action"],
                "confidence": semantic["confidence"],
                "advisory_only": True,
                "reason": semantic["explanation"],
                "alternatives": semantic["alternatives"],
                "safe_alternatives": safe_alternatives,
                "business_value": business_value,
                "why_this_matters": why_this_matters,
                "human_approval_required": human_approval_required,
                "cmdb_source": cmdb_source,
                "cmdb_context": semantic.get("cmdb_context", cmdb_context or {}),
                "retrieved_memories": semantic.get("retrieved_memories", retrieved_memories or []),
            },
        }
