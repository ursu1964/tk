from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class GraphNode:
    node_id: str
    kind: str
    features: dict[str, float] = field(default_factory=dict)


@dataclass
class GraphEdge:
    source: str
    target: str
    weight: float = 1.0


@dataclass
class GraphSample:
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    anchor_incident_id: str | None = None
    scenario: str | None = None
    root_node: str | None = None


def build_graph_sample(
    nodes: list[dict],
    edges: list[dict],
    *,
    anchor_incident_id: str | None = None,
    scenario: str | None = None,
    root_node: str | None = None,
) -> GraphSample:
    return GraphSample(
        nodes=[GraphNode(node_id=str(node["node_id"]), kind=str(node.get("kind", "unknown")), features={k: float(v) for k, v in (node.get("features") or {}).items() if isinstance(v, (int, float))}) for node in nodes],
        edges=[
            GraphEdge(
                source=str(edge["source"]),
                target=str(edge["target"]),
                weight=float(edge.get("weight", 1.0) or 1.0),
            )
            for edge in edges
        ],
        anchor_incident_id=anchor_incident_id,
        scenario=scenario,
        root_node=root_node,
    )
