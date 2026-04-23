from __future__ import annotations

from typing import Any

try:  # pragma: no cover - optional runtime acceleration
    import torch
    import torch.nn as nn
except Exception:  # pragma: no cover
    torch = None  # type: ignore[assignment]
    nn = None  # type: ignore[assignment]


class GraphTransformer(nn.Module if nn is not None else object):  # type: ignore[misc]
    def __init__(self, dim: int = 16, heads: int = 4) -> None:
        if nn is None:  # pragma: no cover - fallback path
            raise RuntimeError("torch is required for GraphTransformer")
        super().__init__()
        self.embedding = nn.Linear(5, dim)
        self.attn = nn.MultiheadAttention(dim, heads, batch_first=True)
        self.ff = nn.Sequential(
            nn.Linear(dim, dim),
            nn.ReLU(),
            nn.Linear(dim, dim),
        )

    def forward(self, x):  # type: ignore[override]
        x = self.embedding(x)
        attn_out, _ = self.attn(x, x, x)
        return self.ff(attn_out)


def _fallback_transform(graph: dict[str, Any]) -> dict[str, Any]:
    nodes = list(graph.get("nodes") or [])
    if not nodes:
        return {"global_embedding": [0.0] * 16, "node_embeddings": [], "attention": [], "summary": {"dominant_node": None, "attention_depth": 0.0}}
    scores = []
    for node in nodes:
        features = list(node.get("features") or [])
        score = float(sum(features[:5]) / max(1, len(features[:5])))
        scores.append(score)
    total = sum(scores) or 1.0
    attention = [round(score / total, 6) for score in scores]
    dominant_idx = max(range(len(scores)), key=lambda idx: scores[idx])
    return {
        "global_embedding": [round(sum(scores) / len(scores), 6)] * 16,
        "node_embeddings": [{"node_id": node["node_id"], "embedding": [round(score, 6)] * 16} for node, score in zip(nodes, scores)],
        "attention": [{"node_id": node["node_id"], "attention": att} for node, att in zip(nodes, attention)],
        "summary": {
            "dominant_node": nodes[dominant_idx]["node_id"],
            "attention_depth": round(max(attention), 6),
            "mode": "fallback",
        },
    }


def run_graph_transformer(graph: dict[str, Any]) -> dict[str, Any]:
    if torch is None:  # pragma: no cover - fallback path
        return _fallback_transform(graph)

    torch.manual_seed(42)
    model = GraphTransformer()
    model.eval()

    nodes = list(graph.get("nodes") or [])
    if not nodes:
        return {
            "global_embedding": [0.0] * 16,
            "node_embeddings": [],
            "attention": [],
            "summary": {"dominant_node": None, "attention_depth": 0.0, "mode": "empty"},
        }

    vectors = [list(node.get("features") or [])[:5] for node in nodes]
    vectors = [vec + [0.0] * (5 - len(vec)) for vec in vectors]
    x = torch.tensor(vectors, dtype=torch.float32).unsqueeze(0)
    with torch.no_grad():
        embeddings = model(x)[0]
    node_embeddings = embeddings.tolist()
    attention = []
    norms = [float(tensor.norm().item()) for tensor in embeddings]
    total = sum(norms) or 1.0
    for node, norm in zip(nodes, norms):
        attention.append({"node_id": node["node_id"], "attention": round(norm / total, 6)})
    dominant_idx = max(range(len(norms)), key=lambda idx: norms[idx])
    return {
        "global_embedding": embeddings.mean(dim=0).tolist(),
        "node_embeddings": [
            {"node_id": node["node_id"], "kind": node.get("kind", "node"), "embedding": emb}
            for node, emb in zip(nodes, node_embeddings)
        ],
        "attention": attention,
        "summary": {
            "dominant_node": nodes[dominant_idx]["node_id"],
            "attention_depth": round(max(attn["attention"] for attn in attention), 6),
            "mode": "torch",
        },
    }
