from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.ml_model_registry import MlModelRegistry


def get_model_lineage(db: Session, model_id) -> dict | None:
    row = db.query(MlModelRegistry).filter(MlModelRegistry.id == model_id).first()
    if row is None:
        return None
    return {
        "id": str(row.id),
        "model_name": row.model_name,
        "version": row.version,
        "status": row.status,
        "environment": row.environment,
        "dataset_version": row.dataset_version,
        "feature_version": row.feature_version,
        "experiment_id": str(row.experiment_id) if row.experiment_id else None,
        "metrics": row.metrics,
        "drift_score": row.drift_score,
        "created_at": row.created_at.isoformat(),
        "promoted_at": row.promoted_at.isoformat() if row.promoted_at else None,
        "deprecated_at": row.deprecated_at.isoformat() if row.deprecated_at else None,
    }
