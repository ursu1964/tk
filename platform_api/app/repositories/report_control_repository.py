from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.report_distribution import ReportDistribution
from app.models.report_override import ReportOverride


class ReportControlRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_distribution(self, snapshot_id) -> ReportDistribution | None:
        return (
            self.db.query(ReportDistribution)
            .filter(ReportDistribution.snapshot_id == snapshot_id)
            .first()
        )

    def ensure_distribution(self, distribution: ReportDistribution) -> ReportDistribution:
        self.db.add(distribution)
        self.db.commit()
        self.db.refresh(distribution)
        return distribution

    def save_distribution(self, distribution: ReportDistribution) -> ReportDistribution:
        self.db.add(distribution)
        self.db.commit()
        self.db.refresh(distribution)
        return distribution

    def list_overrides(self, snapshot_id) -> list[ReportOverride]:
        return (
            self.db.query(ReportOverride)
            .filter(ReportOverride.snapshot_id == snapshot_id)
            .order_by(ReportOverride.requested_at.desc())
            .all()
        )

    def create_override(self, override: ReportOverride) -> ReportOverride:
        self.db.add(override)
        self.db.commit()
        self.db.refresh(override)
        return override
