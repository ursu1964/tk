from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.ml_model_registry import MlModelRegistry


def rollback_model(db: Session, *, environment: str = "local") -> dict | None:
    last_stable = (
        db.query(MlModelRegistry)
        .filter(MlModelRegistry.environment == environment)
        .filter(MlModelRegistry.status == "active")
        .order_by(MlModelRegistry.promoted_at.desc().nullslast(), MlModelRegistry.created_at.desc())
        .first()
    )
    if last_stable is None:
        return None

    last_stable.status = "active"
    db.add(last_stable)
    db.commit()
    db.refresh(last_stable)
    return {
        "model_id": str(last_stable.id),
        "version": last_stable.version,
        "status": last_stable.status,
    }
