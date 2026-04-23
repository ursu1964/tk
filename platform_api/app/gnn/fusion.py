from __future__ import annotations

from app.gnn.dataset import GraphSample
from app.gnn.model import TopologyGNN

ACTION_MAP = {
    0: "restart_db",
    1: "scale_cluster",
    2: "failover",
    3: "do_nothing",
}


class FusionPolicy:
    def __init__(self, gnn: TopologyGNN | None = None) -> None:
        self.gnn = gnn or TopologyGNN()

    def act(self, sample: GraphSample) -> dict:
        scores = self.gnn.score_nodes(sample)
        if not scores:
            return {
                "action_id": 3,
                "action": ACTION_MAP[3],
                "root_node": None,
                "influence_score": 0.0,
                "advisory_only": True,
                "reason": "no graph data",
            }

        root_node = max(scores, key=scores.get)
        root_score = float(scores[root_node])
        root_kind = root_node.split(":", 1)[0] if ":" in root_node else "node"
        chaos = max((float(node.features.get("chaos", 0.0)) for node in sample.nodes), default=0.0)
        if chaos > 0.85:
            action_id = 2
        elif root_kind == "server" and root_score >= 1.0:
            action_id = 0
        elif root_kind == "application" and root_score >= 0.8:
            action_id = 1
        else:
            action_id = 3

        return {
            "action_id": action_id,
            "action": ACTION_MAP[action_id],
            "root_node": root_node,
            "influence_score": round(root_score, 4),
            "advisory_only": True,
            "reason": f"fusion selected {ACTION_MAP[action_id]} from {root_node}",
        }


def predict_action(sample: GraphSample, model: FusionPolicy | None = None) -> dict:
    policy = model or FusionPolicy()
    return policy.act(sample)
