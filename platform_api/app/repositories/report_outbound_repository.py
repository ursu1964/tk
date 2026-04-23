from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.outbound_idempotency_key import OutboundIdempotencyKey
from app.models.report_delivery_execution import ReportDeliveryExecution
from app.models.notification_template import NotificationTemplate
from app.models.report_outbound_job import ReportOutboundJob
from app.models.report_publish_record import ReportPublishRecord


class ReportOutboundRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_job(self, row: ReportOutboundJob) -> ReportOutboundJob:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def save_job(self, row: ReportOutboundJob) -> ReportOutboundJob:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_queued_jobs(
        self,
        limit: int = 10,
        *,
        environment: str | None = None,
        partition_key: str | None = None,
    ) -> list[ReportOutboundJob]:
        query = self.db.query(ReportOutboundJob).filter(ReportOutboundJob.state.in_(["queued", "failed_retryable"]))
        if environment:
            query = query.filter(ReportOutboundJob.environment == environment)
        if partition_key and partition_key not in {"", "all"}:
            query = query.filter(ReportOutboundJob.partition_key == partition_key)
        return query.order_by(ReportOutboundJob.created_at.asc()).limit(limit).all()

    def list_jobs(self, snapshot_id) -> list[ReportOutboundJob]:
        return (
            self.db.query(ReportOutboundJob)
            .filter(ReportOutboundJob.snapshot_id == snapshot_id)
            .order_by(ReportOutboundJob.created_at.desc())
            .all()
        )

    def create_publish_record(self, row: ReportPublishRecord) -> ReportPublishRecord:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_publish_records(self, snapshot_id) -> list[ReportPublishRecord]:
        return (
            self.db.query(ReportPublishRecord)
            .filter(ReportPublishRecord.snapshot_id == snapshot_id)
            .order_by(ReportPublishRecord.published_at.desc())
            .all()
        )

    def list_templates(self) -> list[NotificationTemplate]:
        return (
            self.db.query(NotificationTemplate)
            .order_by(NotificationTemplate.template_code.asc())
            .all()
        )

    def create_execution(self, row: ReportDeliveryExecution) -> ReportDeliveryExecution:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_executions(self, snapshot_id) -> list[ReportDeliveryExecution]:
        job_ids = [item.id for item in self.list_jobs(snapshot_id)]
        if not job_ids:
            return []

        return (
            self.db.query(ReportDeliveryExecution)
            .filter(ReportDeliveryExecution.outbound_job_id.in_(job_ids))
            .order_by(ReportDeliveryExecution.executed_at.desc())
            .all()
        )

    def get_idempotency_key(self, outbound_job_id) -> OutboundIdempotencyKey | None:
        return (
            self.db.query(OutboundIdempotencyKey)
            .filter(OutboundIdempotencyKey.outbound_job_id == outbound_job_id)
            .first()
        )

    def create_idempotency_key(self, row: OutboundIdempotencyKey) -> OutboundIdempotencyKey:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def save_idempotency_key(self, row: OutboundIdempotencyKey) -> OutboundIdempotencyKey:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def get_job(self, job_id) -> ReportOutboundJob | None:
        return (
            self.db.query(ReportOutboundJob)
            .filter(ReportOutboundJob.id == job_id)
            .first()
        )
