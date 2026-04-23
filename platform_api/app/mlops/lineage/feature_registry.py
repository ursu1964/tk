from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.ml_feature_registry import MlFeatureRegistry


def register_feature(db: Session, *, name: str, version: str, definition: str) -> MlFeatureRegistry:
    existing = (
        db.query(MlFeatureRegistry)
        .filter(MlFeatureRegistry.name == name)
        .filter(MlFeatureRegistry.version == version)
        .first()
    )
    if existing is not None:
        if definition and existing.definition != definition:
            existing.definition = definition
            db.commit()
            db.refresh(existing)
        return existing
    row = MlFeatureRegistry(name=name, version=version, definition=definition)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
