from __future__ import annotations


def train_offline(dataset: list[dict], parameters: dict[str, object]) -> dict:
    episodes = int(parameters.get("episodes", 100) or 100)
    signal = sum(float(item.get("reward", 0.0)) for item in dataset) if dataset else 0.0
    return {
        "episodes": episodes,
        "metrics": {
            "mean_reward": round(signal / max(1, len(dataset)), 4),
            "dataset_size": len(dataset),
        },
    }

