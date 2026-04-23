from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.ml_dataset_registry import MlDatasetRegistry


def register_dataset(db: Session, *, dataset_version: str, feature_version: str, time_range: str) -> MlDatasetRegistry:
    row = MlDatasetRegistry(dataset_version=dataset_version, feature_version=feature_version, time_range=time_range)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
