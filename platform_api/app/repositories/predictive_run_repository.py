from __future__ import annotations

import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.predictive_run import PredictiveRun


class PredictiveRunRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, row: PredictiveRun) -> PredictiveRun:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_runs(
        self,
        *,
        tenant_id: str,
        incident_id: str | None = None,
        status: str | None = "completed",
        limit: int = 20,
        offset: int = 0,
    ) -> list[PredictiveRun]:
        stmt = select(PredictiveRun).where(PredictiveRun.tenant_id == tenant_id).order_by(PredictiveRun.created_at.desc())
        if incident_id:
            stmt = stmt.where(PredictiveRun.incident_id == incident_id)
        if status:
            stmt = stmt.where(PredictiveRun.status == status)
        stmt = stmt.offset(offset).limit(limit)
        return self.db.execute(stmt).scalars().all()

    def get_by_id(self, run_id: uuid.UUID, *, tenant_id: str) -> PredictiveRun | None:
        stmt = select(PredictiveRun).where(PredictiveRun.id == run_id, PredictiveRun.tenant_id == tenant_id)
        return self.db.execute(stmt).scalar_one_or_none()
