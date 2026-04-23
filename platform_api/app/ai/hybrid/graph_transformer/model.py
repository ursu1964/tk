from __future__ import annotations

from typing import Any


class GraphTransformer:
    def encode(self, graph_context: dict[str, Any]) -> dict[str, Any]:
        nodes = list(graph_context.get("nodes") or [])
        edges = list(graph_context.get("edges") or [])
        if not nodes:
            return {
                "embeddings": [],
                "attention": [],
                "summary": {
                    "dominant_node": None,
                    "dominant_kind": None,
                    "global_attention": 0.0,
                },
            }

        total_weight = sum(float(node.get("weight", 0.0) or 0.0) for node in nodes) or 1.0
        embeddings: list[dict[str, Any]] = []
        attention: list[dict[str, Any]] = []
        for index, node in enumerate(nodes):
            node_weight = float(node.get("weight", 0.0) or 0.0)
            node_attention = round(node_weight / total_weight, 6)
            embeddings.append(
                {
                    "node_id": node.get("node_id"),
                    "kind": node.get("kind", "node"),
                    "embedding": [
                        round(node_attention, 6),
                        round(node_weight, 6),
                        round(float(node.get("metadata", {}).get("degree", 0.0) or 0.0), 6),
                    ],
                }
            )
            attention.append(
                {
                    "node_id": node.get("node_id"),
                    "attention": node_attention,
                    "rank": index + 1,
                }
            )

        dominant = max(nodes, key=lambda node: float(node.get("weight", 0.0) or 0.0))
        return {
            "embeddings": embeddings,
            "attention": attention,
            "summary": {
                "dominant_node": dominant.get("node_id"),
                "dominant_kind": dominant.get("kind", "node"),
                "global_attention": round(sum(item["attention"] for item in attention), 6),
                "edge_count": len(edges),
            },
        }
