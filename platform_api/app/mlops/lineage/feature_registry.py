from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.ml_feature_registry import MlFeatureRegistry


def register_feature(db: Session, *, name: str, version: str, definition: str) -> MlFeatureRegistry:
    row = MlFeatureRegistry(name=name, version=version, definition=definition)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
