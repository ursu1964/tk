from __future__ import annotations

from collections import defaultdict

from app.gnn.dataset import GraphSample


def build_propagation_path(sample: GraphSample, root_node: str) -> list[str]:
    graph: dict[str, list[str]] = defaultdict(list)
    for edge in sample.edges:
        graph[edge.source].append(edge.target)

    path = [root_node]
    visited = {root_node}
    frontier = [root_node]
    while frontier:
        node = frontier.pop(0)
        for target in graph.get(node, []):
            if target in visited:
                continue
            visited.add(target)
            path.append(target)
            frontier.append(target)
    return path
