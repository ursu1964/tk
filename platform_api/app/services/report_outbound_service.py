from __future__ import annotations

import uuid
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.core.config import settings
from app.domain.reporting.delivery_metrics import build_delivery_metrics
from app.domain.reporting.notification_templates import render_template
from app.domain.reporting.queue_partitioning import build_partition_key
from app.domain.reporting.outbound_dispatch import select_template_for_channel
from app.domain.reporting.portal_publish import build_portal_publish_url
from app.models.report_outbound_job import ReportOutboundJob
from app.models.report_publish_record import ReportPublishRecord
from app.repositories.report_outbound_repository import ReportOutboundRepository
from app.repositories.report_repository import ReportRepository
from app.services.report_control_plane_service import ReportControlPlaneService
from app.services.report_delivery_service import ReportDeliveryService
from app.services.report_execution_service import ReportExecutionService


class ReportOutboundService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ReportRepository(db)
        self.outbound_repo = ReportOutboundRepository(db)

    def _validate_release_ready(self, snapshot_id: uuid.UUID) -> None:
        control_plane = ReportControlPlaneService(self.db).get_control_plane(snapshot_id=snapshot_id, role="manager")
        delivery_plane = ReportDeliveryService(self.db).get_delivery_plane(snapshot_id)

        if control_plane is None or delivery_plane is None:
            raise ValueError("Snapshot not found")

        distribution = control_plane.get("distribution") or {}
        if distribution.get("state") != "released":
            raise ValueError("Snapshot must be released before outbound dissemination")

        if not delivery_plane.get("release_history"):
            raise ValueError("No release history recorded for snapshot")

    def get_outbound_plane(self, snapshot_id: uuid.UUID) -> dict | None:
        snapshot = self.repo.get_snapshot_by_id(snapshot_id)
        if snapshot is None:
            return None

        jobs = self.outbound_repo.list_jobs(snapshot.id)
        records = self.outbound_repo.list_publish_records(snapshot.id)
        executions = self.outbound_repo.list_executions(snapshot.id)
        templates = self.outbound_repo.list_templates()
        metrics = build_delivery_metrics(jobs=jobs, executions=executions)

        summary = [
            f"{len(jobs)} outbound job(s) recorded.",
            f"{len(records)} publish record(s) recorded.",
            f"{len([x for x in jobs if x.state == 'delivered'])} outbound job(s) delivered.",
            f"{len([x for x in jobs if 'failed' in x.state])} outbound job(s) in failed state.",
            f"{len(executions)} delivery execution(s) recorded.",
        ]

        return {
            "outbound_jobs": [
                {
                    "id": str(item.id),
                    "channel_code": item.channel_code,
                    "group_code": item.group_code,
                    "state": item.state,
                    "retry_count": item.retry_count,
                    "max_retries": item.max_retries,
                    "last_error": item.last_error,
                    "next_retry_at": item.next_retry_at.isoformat() if item.next_retry_at else None,
                }
                for item in jobs
            ],
            "publish_records": [
                {
                    "id": str(item.id),
                    "publish_target": item.publish_target,
                    "publish_url": item.publish_url,
                    "published_by": item.published_by,
                    "published_at": item.published_at.isoformat(),
                    "note": item.note,
                }
                for item in records
            ],
            "templates": [
                {
                    "template_code": item.template_code,
                    "channel_code": item.channel_code,
                    "enabled": item.enabled,
                }
                for item in templates
            ],
            "executions": [
                {
                    "id": str(item.id),
                    "outbound_job_id": str(item.outbound_job_id),
                    "provider": item.provider,
                    "execution_state": item.execution_state,
                    "provider_message_id": item.provider_message_id,
                    "duration_ms": item.duration_ms,
                    "error_code": item.error_code,
                    "error_message": item.error_message,
                    "executed_at": item.executed_at.isoformat(),
                }
                for item in executions
            ],
            "metrics": metrics,
            "summary": summary,
        }

    def queue_email_job(
        self,
        *,
        snapshot_id: uuid.UUID,
        group_code: str,
        actor: str | None,
    ) -> dict | None:
        snapshot = self.repo.get_snapshot_by_id(snapshot_id)
        if snapshot is None:
            return None

        self._validate_release_ready(snapshot.id)

        channel_code = "email_digest"
        template_code = select_template_for_channel(channel_code)
        rendered = render_template(template_code=template_code, snapshot_payload=snapshot.payload)

        job = ReportOutboundJob(
            snapshot_id=snapshot.id,
            environment=settings.OUTBOUND_WORKER_ENVIRONMENT,
            channel_code=channel_code,
            group_code=group_code,
            priority=0,
            partition_key=build_partition_key(channel_code=channel_code, priority=0),
            state="queued",
            retry_count=0,
            max_retries=3,
            payload={
                "template_code": template_code,
                "subject": rendered["subject"],
                "body_html": rendered["body_html"],
                "recipients": [f"{group_code}@local"],
            },
            updated_at=datetime.now(timezone.utc),
        )
        self.outbound_repo.create_job(job)
        return self.get_outbound_plane(snapshot.id)

    def process_email_job(
        self,
        *,
        job_id: uuid.UUID,
        recipients: list[str],
    ) -> dict | None:
        job = self.outbound_repo.get_job(job_id)
        if job is None:
            return None

        execution_service = ReportExecutionService(self.db)
        return execution_service.process_job(job, recipients)

    def publish_to_portal(
        self,
        *,
        snapshot_id: uuid.UUID,
        actor: str | None,
        note: str | None,
    ) -> dict | None:
        snapshot = self.repo.get_snapshot_by_id(snapshot_id)
        if snapshot is None:
            return None

        self._validate_release_ready(snapshot.id)

        url = build_portal_publish_url(snapshot_id=str(snapshot.id))

        self.outbound_repo.create_publish_record(
            ReportPublishRecord(
                snapshot_id=snapshot.id,
                publish_target="internal_portal",
                publish_url=url,
                published_by=actor,
                note=note,
            )
        )

        return self.get_outbound_plane(snapshot.id)
