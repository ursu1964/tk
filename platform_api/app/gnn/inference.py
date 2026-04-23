from __future__ import annotations

from app.gnn.dataset import GraphSample
from app.gnn.model import TopologyGNN
from app.gnn.utils import build_propagation_path


def predict_root_cause(model: TopologyGNN, sample: GraphSample) -> dict:
    scores = model.score_nodes(sample)
    if not scores:
        return {
            "root_node": None,
            "influence_score": 0.0,
            "propagation_path": [],
            "node_scores": {},
            "summary": "No graph data available",
        }

    root_node = max(scores, key=scores.get)
    max_score = scores[root_node]
    path = build_propagation_path(sample, root_node)
    return {
        "root_node": root_node,
        "influence_score": round(max_score, 4),
        "propagation_path": path,
        "node_scores": scores,
        "summary": f"Root cause candidate {root_node} with influence score {max_score:.2f}",
    }
