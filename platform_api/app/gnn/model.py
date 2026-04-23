from __future__ import annotations

from collections import defaultdict

from app.gnn.dataset import GraphSample


class TopologyGNN:
    def __init__(self) -> None:
        self.node_bias: dict[str, float] = defaultdict(float)
        self.edge_weight: dict[tuple[str, str], float] = defaultdict(lambda: 0.5)

    def score_nodes(self, sample: GraphSample) -> dict[str, float]:
        incoming: dict[str, float] = defaultdict(float)
        outgoing: dict[str, float] = defaultdict(float)

        for edge in sample.edges:
            weight = float(edge.weight)
            outgoing[edge.source] += weight
            incoming[edge.target] += weight
            self.edge_weight[(edge.source, edge.target)] = round(
                0.8 * self.edge_weight[(edge.source, edge.target)] + 0.2 * weight,
                4,
            )

        scores: dict[str, float] = {}
        for node in sample.nodes:
            feature_mass = sum(float(value) for value in node.features.values())
            structural_mass = outgoing[node.node_id] * 1.2 - incoming[node.node_id] * 0.8
            score = feature_mass * 0.6 + structural_mass + self.node_bias[node.node_id]
            scores[node.node_id] = round(score, 4)
        return scores

    def update(self, sample: GraphSample, *, target_root_node: str) -> float:
        scores = self.score_nodes(sample)
        total_error = 0.0
        for node_id, score in scores.items():
            expected = 1.0 if node_id == target_root_node else 0.0
            error = expected - min(1.0, max(0.0, score))
            self.node_bias[node_id] += 0.05 * error
            total_error += error * error
        return round(total_error / max(1, len(scores)), 6)
