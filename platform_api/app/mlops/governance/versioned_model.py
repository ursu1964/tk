from __future__ import annotations


def as_model_snapshot(model) -> dict:
    return {
        "model_name": getattr(model, "model_name", "unknown"),
        "version": getattr(model, "version", "unknown"),
        "dataset_version": getattr(model, "dataset_version", None),
        "feature_version": getattr(model, "feature_version", None),
    }
