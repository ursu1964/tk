from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.ml_experiment import MlExperiment
from app.mlops.experiments.experiment_store import ExperimentStore


def track_experiment(
    db: Session,
    *,
    model_name: str,
    parameters: dict,
    dataset_version: str,
    feature_version: str,
    metrics: dict,
) -> MlExperiment:
    store = ExperimentStore(db)
    return store.create(
        MlExperiment(
            model_name=model_name,
            parameters=parameters,
            dataset_version=dataset_version,
            feature_version=feature_version,
            metrics=metrics,
        )
    )
