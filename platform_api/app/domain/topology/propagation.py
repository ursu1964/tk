from __future__ import annotations


def propagate_chaos(graph, base_chaos: dict[str, float], damping: float = 0.3, iterations: int = 2) -> dict[str, float]:
    effective = {node: float(base_chaos.get(node, 0.0)) for node in graph.nodes}

    for _ in range(max(1, iterations)):
        updated = dict(effective)
        for node in graph.nodes:
            parent_influence = sum(effective.get(parent, 0.0) for parent in graph.parents_of(node))
            updated[node] = min(1.0, max(0.0, float(base_chaos.get(node, 0.0)) + (damping * parent_influence)))
        effective = updated

    return effective

