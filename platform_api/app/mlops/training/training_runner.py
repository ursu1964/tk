from __future__ import annotations

from dataclasses import dataclass
from statistics import mean

from sqlalchemy.orm import Session

from app.core.config import settings
from app.mlops.evaluation.backtest_engine import backtest
from app.mlops.evaluation.metrics import evaluate_backtest
from app.mlops.experiments.tracker import track_experiment
from app.mlops.lineage.dataset_registry import register_dataset
from app.mlops.lineage.feature_registry import register_feature
from app.mlops.lineage.dataset_registry import register_dataset
from app.mlops.lineage.versioning import now_version
from app.mlops.training.dataset_snapshot import snapshot_dataset
from app.mlops.training.sequence_trainer import train_sequence_model
from app.mlops.training.reproducibility import set_seed
from app.models.ml_model_registry import MlModelRegistry


@dataclass
class DeterministicForecastModel:
    model_name: str
    version: str
    dataset_version: str
    feature_version: str
    slope: float
    bias: float
    window: int = 12

    def predict(self, window_series: list[float]) -> float:
        values = [float(item) for item in window_series if item is not None]
        if not values:
            return 0.0
        latest = values[-1]
        if len(values) > 1:
            slope = (values[-1] - values[0]) / max(1, len(values) - 1)
        else:
            slope = self.slope
        return round(max(0.0, latest + (slope * 0.8) + self.bias), 2)


def _build_model(series: list[float], *, model_name: str, dataset_version: str, feature_version: str) -> DeterministicForecastModel:
    cleaned = [float(item) for item in series if item is not None]
    if len(cleaned) > 1:
        slope = (cleaned[-1] - cleaned[0]) / max(1, len(cleaned) - 1)
    else:
        slope = 0.0
    bias = mean(cleaned[-3:]) - cleaned[-1] if len(cleaned) >= 3 else 0.0
    version = now_version(model_name)
    return DeterministicForecastModel(
        model_name=model_name,
        version=version,
        dataset_version=dataset_version,
        feature_version=feature_version,
        slope=slope,
        bias=bias * 0.1,
    )


def train_model(
    db: Session,
    *,
    model_name: str,
    series: list[float],
    feature_definition: str,
    environment: str | None = None,
) -> dict:
    set_seed(42)
    dataset_version = snapshot_dataset(series)
    feature_version = now_version("feature")
    register_feature(db, name=f"{model_name}.pressure", version=feature_version, definition=feature_definition)
    register_dataset(
        db,
        dataset_version=dataset_version,
        feature_version=feature_version,
        time_range=f"latest-{len(series)}-points",
    )

    model = _build_model(series, model_name=model_name, dataset_version=dataset_version, feature_version=feature_version)
    backtest_results = backtest(model, series, window=min(12, max(3, len(series) // 2)))
    metrics = evaluate_backtest(backtest_results, threshold=max(series) * 0.75 if series else 0.0)
    metrics = {
        **metrics,
        "slope": model.slope,
        "bias": model.bias,
        "predicted_pressure": model.predict(series[-min(len(series), model.window) :]) if series else 0.0,
    }

    experiment = track_experiment(
        db,
        model_name=model_name,
        parameters={
            "slope": model.slope,
            "bias": model.bias,
            "window": model.window,
        },
        dataset_version=dataset_version,
        feature_version=feature_version,
        metrics=metrics,
    )

    sequence_training = train_sequence_model(
        series=series,
        model_name=model_name,
        dataset_version=dataset_version,
        feature_version=feature_version,
        feature_definition=feature_definition,
    )
    sequence_experiment = track_experiment(
        db,
        model_name=sequence_training["model_name"],
        parameters=sequence_training["parameters"],
        dataset_version=sequence_training["dataset_version"],
        feature_version=sequence_training["feature_version"],
        metrics=sequence_training["metrics"],
    )
    sequence_registry = MlModelRegistry(
        model_name=sequence_training["model_name"],
        version=sequence_training["version"],
        status="validated" if sequence_training["metrics"]["mae"] < 10 else "training",
        environment=environment or settings.APP_ENV,
        dataset_version=sequence_training["dataset_version"],
        feature_version=sequence_training["feature_version"],
        experiment_id=sequence_experiment.id,
        metrics=sequence_training["metrics"],
        drift_score=0.0,
    )
    db.add(sequence_registry)
    db.commit()
    db.refresh(sequence_registry)

    registry = MlModelRegistry(
        model_name=model_name,
        version=model.version,
        status="validated" if metrics["mae"] < 10 else "training",
        environment=environment or settings.APP_ENV,
        dataset_version=dataset_version,
        feature_version=feature_version,
        experiment_id=experiment.id,
        metrics=metrics,
        drift_score=0.0,
    )
    db.add(registry)
    db.commit()
    db.refresh(registry)

    return {
        "model": {
            "id": str(registry.id),
            "model_name": registry.model_name,
            "version": registry.version,
            "status": registry.status,
            "environment": registry.environment,
            "dataset_version": registry.dataset_version,
            "feature_version": registry.feature_version,
            "experiment_id": str(registry.experiment_id) if registry.experiment_id else None,
            "metrics": registry.metrics,
            "drift_score": registry.drift_score,
        },
        "experiment": {
            "id": str(experiment.id),
            "model_name": experiment.model_name,
            "parameters": experiment.parameters,
            "dataset_version": experiment.dataset_version,
            "feature_version": experiment.feature_version,
            "metrics": experiment.metrics,
            "created_at": experiment.created_at.isoformat(),
        },
        "sequence_model": {
            "id": str(sequence_registry.id),
            "model_name": sequence_registry.model_name,
            "version": sequence_registry.version,
            "status": sequence_registry.status,
            "environment": sequence_registry.environment,
            "dataset_version": sequence_registry.dataset_version,
            "feature_version": sequence_registry.feature_version,
            "experiment_id": str(sequence_registry.experiment_id) if sequence_registry.experiment_id else None,
            "metrics": sequence_registry.metrics,
            "drift_score": sequence_registry.drift_score,
        },
        "sequence_experiment": {
            "id": str(sequence_experiment.id),
            "model_name": sequence_experiment.model_name,
            "parameters": sequence_experiment.parameters,
            "dataset_version": sequence_experiment.dataset_version,
            "feature_version": sequence_experiment.feature_version,
            "metrics": sequence_experiment.metrics,
            "created_at": sequence_experiment.created_at.isoformat(),
        },
        "sequence_backtest": sequence_training["backtest"],
        "sequence_metrics": sequence_training["metrics"],
        "sequence_summary": sequence_training["summary"],
        "backtest": backtest_results,
        "metrics": metrics,
    }
