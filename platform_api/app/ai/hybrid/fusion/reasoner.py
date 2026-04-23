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
        prompt = build_reasoning_prompt(
            graph_summary=graph_summary["summary"],
            graph_context=graph_context,
            forecast=forecast,
            anomaly_summary=anomaly_summary,
            advisory=advisory,
            shadow_ai_plan=shadow_ai_plan,
        )
        semantic = self.semantic_reasoner.reason(prompt)
        return {
            "mode": "shadow",
            "graph": graph_context,
            "graph_summary": graph_summary["summary"],
            "semantic": semantic,
            "recommendation": {
                "action": semantic["recommended_action"],
                "confidence": semantic["confidence"],
                "advisory_only": True,
                "reason": semantic["explanation"],
                "alternatives": semantic["alternatives"],
            },
        }
