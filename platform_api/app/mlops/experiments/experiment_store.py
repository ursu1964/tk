from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.ml_experiment import MlExperiment


class ExperimentStore:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, row: MlExperiment) -> MlExperiment:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list(self, limit: int = 50) -> list[MlExperiment]:
        return (
            self.db.query(MlExperiment)
            .order_by(MlExperiment.created_at.desc())
            .limit(limit)
            .all()
        )

    def get(self, experiment_id) -> MlExperiment | None:
        return self.db.query(MlExperiment).filter(MlExperiment.id == experiment_id).first()
