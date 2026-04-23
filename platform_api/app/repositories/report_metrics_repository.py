from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.report_delivery_execution import ReportDeliveryExecution
from app.models.report_outbound_job import ReportOutboundJob


class ReportMetricsRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_executions_for_snapshot(self, snapshot_id) -> list[ReportDeliveryExecution]:
        job_ids = [
            row[0]
            for row in self.db.query(ReportOutboundJob.id).filter(ReportOutboundJob.snapshot_id == snapshot_id).all()
        ]
        if not job_ids:
            return []

        return (
            self.db.query(ReportDeliveryExecution)
            .filter(ReportDeliveryExecution.outbound_job_id.in_(job_ids))
            .order_by(ReportDeliveryExecution.executed_at.desc())
            .all()
        )
