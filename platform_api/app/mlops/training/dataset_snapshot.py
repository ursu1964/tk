from __future__ import annotations

from app.mlops.training.reproducibility import hash_data


def snapshot_dataset(data) -> str:
    return hash_data(data)
