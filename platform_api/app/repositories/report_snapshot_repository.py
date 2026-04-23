from __future__ import annotations

import uuid
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.report_snapshot import ReportSnapshot


class ReportSnapshotRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, snapshot: ReportSnapshot) -> ReportSnapshot:
        self.db.add(snapshot)
        self.db.commit()
        self.db.refresh(snapshot)
        return snapshot

    def list_snapshots(self, limit: int = 50, offset: int = 0) -> Sequence[ReportSnapshot]:
        stmt = (
            select(ReportSnapshot)
            .order_by(ReportSnapshot.generated_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return self.db.execute(stmt).scalars().all()

    def get_by_id(self, snapshot_id: uuid.UUID) -> ReportSnapshot | None:
        stmt = select(ReportSnapshot).where(ReportSnapshot.id == snapshot_id)
        return self.db.execute(stmt).scalar_one_or_none()
