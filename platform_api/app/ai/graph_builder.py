from __future__ import annotations

from typing import Any


def _node_features(*, priority: float, chaos: float, pressure: float, entropy: float, degree: float) -> list[float]:
    return [
        round(float(chaos), 6),
        round(float(pressure), 6),
        round(float(entropy), 6),
        round(float(priority), 6),
        round(float(degree), 6),
    ]


def build_graph(context: dict[str, Any]) -> dict[str, Any]:
    incident_detail = dict(context.get("incident_detail") or {})
    topology = dict(context.get("topology") or {})
    graph_map = dict(topology.get("graph") or {})
    base_chaos = dict(topology.get("base_chaos") or {})
    effective_chaos = dict(topology.get("effective_chaos") or {})
    nodes_in = list(context.get("nodes") or [])
    edges_in = list(context.get("edges") or [])

    if not nodes_in:
        node_ids = set(base_chaos.keys()) | set(effective_chaos.keys()) | set(graph_map.keys())
        for targets in graph_map.values():
            node_ids.update(targets or [])
        for node_id in sorted(node_ids):
            kind = node_id.split(":", 1)[0] if ":" in node_id else "node"
            nodes_in.append(
                {
                    "node_id": node_id,
                    "kind": kind,
                    "features": {
                        "chaos": float(effective_chaos.get(node_id, base_chaos.get(node_id, 0.0)) or 0.0),
                        "pressure": float(context.get("pressure", incident_detail.get("pressure", 0.0)) or 0.0),
                        "entropy": float(context.get("entropy", 0.0) or 0.0),
                        "priority": float(context.get("priority", incident_detail.get("priority", 3)) or 3),
                    },
                }
            )

    if not edges_in:
        for source, targets in graph_map.items():
            for target in targets or []:
                edges_in.append(
                    {
                        "source": source,
                        "target": target,
                        "weight": float(effective_chaos.get(source, 0.5) or 0.5),
                    }
                )

    node_count = len(nodes_in)
    degree_by_node: dict[str, float] = {}
    for edge in edges_in:
        degree_by_node[edge["source"]] = degree_by_node.get(edge["source"], 0.0) + 1.0
        degree_by_node[edge["target"]] = degree_by_node.get(edge["target"], 0.0) + 1.0

    nodes: list[dict[str, Any]] = []
    for node in nodes_in:
        node_id = str(node["node_id"])
        features = dict(node.get("features") or {})
        chaos = float(features.get("chaos", features.get("effective_chaos", 0.0)) or 0.0)
        pressure = float(features.get("pressure", context.get("pressure", incident_detail.get("pressure", 0.0))) or 0.0)
        entropy = float(features.get("entropy", context.get("entropy", 0.0)) or 0.0)
        priority = float(features.get("priority", context.get("priority", incident_detail.get("priority", 3))) or 3)
        degree = float(degree_by_node.get(node_id, features.get("degree", 0.0) or 0.0))
        nodes.append(
            {
                "node_id": node_id,
                "kind": str(node.get("kind", "node")),
                "features": _node_features(priority=priority, chaos=chaos, pressure=pressure, entropy=entropy, degree=degree),
                "metadata": {
                    "priority": priority,
                    "chaos": chaos,
                    "pressure": pressure,
                    "entropy": entropy,
                    "degree": degree,
                },
            }
        )

    return {
        "incident_id": str(context.get("incident_id") or incident_detail.get("sys_id") or "unknown"),
        "nodes": nodes,
        "edges": edges_in,
        "node_count": node_count,
        "edge_count": len(edges_in),
        "topology": topology,
    }
