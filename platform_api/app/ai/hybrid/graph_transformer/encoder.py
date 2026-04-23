from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class GraphNode:
    node_id: str
    weight: float
    kind: str = "node"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class GraphEdge:
    source: str
    target: str
    weight: float


def _node_kind(node_id: str) -> str:
    if ":" in node_id:
        return node_id.split(":", 1)[0]
    return "node"


def encode_graph_context(
    *,
    topology: dict[str, Any],
    context: dict[str, Any],
    forecast: dict[str, Any],
    anomaly_summary: dict[str, Any],
) -> dict[str, Any]:
    graph = topology.get("graph") or {}
    base_chaos = topology.get("base_chaos") or {}
    effective_chaos = topology.get("effective_chaos") or {}
    system_chaos = float(topology.get("system_chaos", 0.0) or 0.0)

    node_ids = set(base_chaos.keys()) | set(effective_chaos.keys()) | set(graph.keys())
    for targets in graph.values():
        node_ids.update(targets or [])

    nodes: list[GraphNode] = []
    for node_id in sorted(node_ids):
        degree = float(len(graph.get(node_id, []) or []))
        incoming = float(sum(1 for targets in graph.values() if node_id in (targets or [])))
        node_weight = (
            float(base_chaos.get(node_id, 0.0) or 0.0) * 0.3
            + float(effective_chaos.get(node_id, 0.0) or 0.0) * 0.55
            + degree * 0.12
            + incoming * 0.08
            + system_chaos * 0.25
        )
        nodes.append(
            GraphNode(
                node_id=node_id,
                weight=round(node_weight, 4),
                kind=_node_kind(node_id),
                metadata={
                    "degree": degree,
                    "incoming": incoming,
                    "base_chaos": float(base_chaos.get(node_id, 0.0) or 0.0),
                    "effective_chaos": float(effective_chaos.get(node_id, 0.0) or 0.0),
                },
            )
        )

    edges: list[GraphEdge] = []
    for source, targets in graph.items():
        for target in targets or []:
            edges.append(
                GraphEdge(
                    source=source,
                    target=target,
                    weight=round(
                        float(effective_chaos.get(source, 0.5) or 0.5) * 0.65
                        + float(effective_chaos.get(target, 0.5) or 0.5) * 0.35,
                        4,
                    ),
                )
            )

    scenario = str(context.get("scenario_description") or context.get("scenario_code") or "unknown")
    incident_weight = float(context.get("priority") or 0.0)
    forecast_peak = float(forecast.get("peak", 0.0) or 0.0)
    anomaly_confidence = float(anomaly_summary.get("confidence", 0.0) or 0.0)

    return {
        "scenario": scenario,
        "incident_weight": incident_weight,
        "forecast_peak": forecast_peak,
        "anomaly_confidence": anomaly_confidence,
        "node_count": len(nodes),
        "edge_count": len(edges),
        "nodes": [node.__dict__ for node in nodes],
        "edges": [edge.__dict__ for edge in edges],
    }
