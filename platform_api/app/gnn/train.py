from __future__ import annotations

from app.gnn.dataset import GraphSample
from app.gnn.model import TopologyGNN


def train(model: TopologyGNN, samples: list[GraphSample], epochs: int = 25) -> dict:
    history: list[dict[str, float | int]] = []
    loss = 0.0
    for epoch in range(epochs):
        epoch_loss = 0.0
        for sample in samples:
            if not sample.root_node:
                continue
            epoch_loss += model.update(sample, target_root_node=sample.root_node)
        epoch_loss = round(epoch_loss / max(1, len(samples)), 6)
        loss = epoch_loss
        history.append({"epoch": epoch + 1, "loss": epoch_loss})
    return {
        "model": model,
        "epochs": epochs,
        "samples": len(samples),
        "sample_count": len(samples),
        "loss": loss,
        "history": history,
    }
