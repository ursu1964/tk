from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.ml_dataset_registry import MlDatasetRegistry


def register_dataset(db: Session, *, dataset_version: str, feature_version: str, time_range: str) -> MlDatasetRegistry:
    existing = (
        db.query(MlDatasetRegistry)
        .filter(MlDatasetRegistry.dataset_version == dataset_version)
        .first()
    )
    if existing is not None:
        if existing.feature_version != feature_version:
            existing.feature_version = feature_version
        if existing.time_range != time_range:
            existing.time_range = time_range
        db.commit()
        db.refresh(existing)
        return existing
    row = MlDatasetRegistry(dataset_version=dataset_version, feature_version=feature_version, time_range=time_range)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
