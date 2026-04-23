from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.autonomy_ml_forecast_snapshot import AutonomyMlForecastSnapshot
from app.models.autonomy_policy_tuning import AutonomyPolicyTuning


class AutonomyMlRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_forecast_snapshot(self, row: AutonomyMlForecastSnapshot) -> AutonomyMlForecastSnapshot:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_forecast_snapshots(self, limit: int = 20) -> list[AutonomyMlForecastSnapshot]:
        return (
            self.db.query(AutonomyMlForecastSnapshot)
            .order_by(AutonomyMlForecastSnapshot.created_at.desc())
            .limit(limit)
            .all()
        )

    def create_tuning_snapshot(self, row: AutonomyPolicyTuning) -> AutonomyPolicyTuning:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_tuning_snapshots(self, limit: int = 20) -> list[AutonomyPolicyTuning]:
        return (
            self.db.query(AutonomyPolicyTuning)
            .order_by(AutonomyPolicyTuning.created_at.desc())
            .limit(limit)
            .all()
        )
