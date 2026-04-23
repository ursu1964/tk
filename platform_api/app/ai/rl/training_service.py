from __future__ import annotations

from statistics import mean
from typing import Any

from app.ai.rl.dataset import build_real_training_dataset
from app.ai.rl.model import RLModel
from app.core.config import settings
from app.mlops.lineage.versioning import now_version


def train_from_real_dataset(
    db=None,
    *,
    tenant_id: str | None = None,
    limit: int = 200,
    epochs: int = 5,
    dataset: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    if dataset is None:
        dataset = build_real_training_dataset(db=db, tenant_id=tenant_id, limit=limit)
    if not dataset:
        return {
            "status": "skipped",
            "reason": "no_dataset",
            "dataset_size": 0,
            "history": [],
        }

    feature_width = max(len(sample.get("state_vector") or []) for sample in dataset) if dataset else 8
    model = RLModel(input_dim=max(8, feature_width), output_dim=4)
    history: list[dict[str, Any]] = []
    for epoch in range(max(1, epochs)):
        total_reward = 0.0
        action_counts = [0, 0, 0, 0]
        for sample in dataset:
            state = sample.get("state_vector") or sample.get("state") or []
            action_id = int(sample.get("action_id", 3) or 3)
            reward = float(sample.get("reward", 0.0) or 0.0)
            target = reward + 0.25 * max(model.forward(state) or [0.0])
            model.update(state, action_id, target, lr=0.05)
            total_reward += reward
            action_counts[action_id] += 1
        history.append(
            {
                "epoch": epoch + 1,
                "reward": round(total_reward, 4),
                "mean_reward": round(total_reward / max(1, len(dataset)), 4),
                "action_counts": action_counts,
            }
        )

    dataset_version = now_version("rl-dataset")
    feature_version = now_version("rl-feature")
    if db is not None:
        from app.mlops.experiments.tracker import track_experiment
        from app.mlops.lineage.dataset_registry import register_dataset
        from app.mlops.lineage.feature_registry import register_feature
        from app.models.ml_model_registry import MlModelRegistry

        feature_definition = "observability metrics + action outcomes for RL training"
        register_feature(
            db,
            name="cognitive_rl.state",
            version=feature_version,
            definition=feature_definition,
        )
        register_dataset(
            db,
            dataset_version=dataset_version,
            feature_version=feature_version,
            time_range=f"latest-{len(dataset)}-samples",
        )
        experiment = track_experiment(
            db,
            model_name="cognitive_rl_policy",
            parameters={"epochs": epochs, "limit": limit},
            dataset_version=dataset_version,
            feature_version=feature_version,
            metrics={
                "mean_reward": round(mean(sample["reward"] for sample in dataset), 4),
                "dataset_size": len(dataset),
            },
        )
        registry = MlModelRegistry(
            model_name="cognitive_rl_policy",
            version=now_version("cognitive_rl_policy"),
            status="validated" if mean(sample["reward"] for sample in dataset) >= 0 else "training",
            environment=settings.APP_ENV,
            dataset_version=dataset_version,
            feature_version=feature_version,
            experiment_id=experiment.id,
            metrics={
                "history": history,
                "weights": model.weights,
                "bias": model.bias,
                "dataset_size": len(dataset),
                "mean_reward": round(mean(sample["reward"] for sample in dataset), 4),
            },
            drift_score=0.0,
        )
        db.add(registry)
        db.commit()
        db.refresh(registry)
        model_payload = {
            "id": str(registry.id),
            "model_name": registry.model_name,
            "version": registry.version,
            "status": registry.status,
            "environment": registry.environment,
            "dataset_version": registry.dataset_version,
            "feature_version": registry.feature_version,
            "metrics": registry.metrics,
            "drift_score": registry.drift_score,
        }
    else:
        model_payload = {
            "model_name": "cognitive_rl_policy",
            "version": now_version("cognitive_rl_policy"),
            "status": "shadow",
            "environment": tenant_id or "local",
            "dataset_version": dataset_version,
            "feature_version": feature_version,
            "metrics": {
                "history": history,
                "weights": model.weights,
                "bias": model.bias,
                "dataset_size": len(dataset),
                "mean_reward": round(mean(sample["reward"] for sample in dataset), 4),
            },
            "drift_score": 0.0,
        }

    return {
        "status": "completed",
        "dataset_size": len(dataset),
        "dataset_version": dataset_version,
        "feature_version": feature_version,
        "model": model_payload,
        "history": history,
        "samples": dataset[:25],
    }
