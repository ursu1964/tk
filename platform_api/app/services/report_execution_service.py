from __future__ import annotations

import time
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import get_logger
from app.domain.reporting.failure_isolation import classify_failure
from app.domain.reporting.idempotency_guard import build_idempotency_key
from app.domain.reporting.queue_partitioning import is_partition_match
from app.domain.reporting.provider_factory import build_email_adapter
from app.domain.reporting.retry_policy import mark_retry
from app.models.outbound_idempotency_key import OutboundIdempotencyKey
from app.models.report_delivery_execution import ReportDeliveryExecution
from app.repositories.report_outbound_repository import ReportOutboundRepository
from app.services.runtime_recovery_service import RuntimeRecoveryService

logger = get_logger(__name__)


class ReportExecutionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ReportOutboundRepository(db)
        self.email_adapter = build_email_adapter()

    def process_job(self, job, recipients: list[str]) -> dict:
        idem = self.repo.get_idempotency_key(job.id)
        if idem is None:
            idem = self.repo.create_idempotency_key(
                OutboundIdempotencyKey(
                    outbound_job_id=job.id,
                    idempotency_key=build_idempotency_key(
                        outbound_job_id=str(job.id),
                        channel_code=job.channel_code,
                        group_code=job.group_code,
                    ),
                )
            )

        if idem.consumed:
            return {"job_id": str(job.id), "state": "deduplicated"}

        started = time.perf_counter()
        job.state = "sending"
        job.updated_at = datetime.now(timezone.utc)
        self.repo.save_job(job)

        try:
            result = self.email_adapter.send_email(
                subject=job.payload.get("subject", "Report"),
                body_html=job.payload.get("body_html", "<p>Report</p>"),
                recipients=recipients,
                metadata={"job_id": str(job.id), "idempotency_key": idem.idempotency_key},
            )

            duration_ms = int((time.perf_counter() - started) * 1000)
            job.state = "delivered"
            job.updated_at = datetime.now(timezone.utc)
            job.last_error = None
            job.next_retry_at = None
            self.repo.save_job(job)

            idem.consumed = True
            idem.consumed_at = datetime.now(timezone.utc)
            self.repo.save_idempotency_key(idem)

            self.repo.create_execution(
                ReportDeliveryExecution(
                    outbound_job_id=job.id,
                    provider=result.get("provider", settings.EMAIL_PROVIDER),
                    execution_state="delivered",
                    provider_message_id=result.get("message_id"),
                    duration_ms=duration_ms,
                    execution_metadata=result,
                )
            )

            return {"job_id": str(job.id), "state": job.state, "duration_ms": duration_ms}
        except Exception as exc:
            duration_ms = int((time.perf_counter() - started) * 1000)
            failure = classify_failure(exc)

            if failure["retryable"]:
                retry = mark_retry(retry_count=job.retry_count, max_retries=job.max_retries)
            else:
                retry = {"state": "failed_terminal", "retry_count": job.max_retries, "next_retry_at": None}

            job.state = retry["state"]
            job.retry_count = retry["retry_count"]
            job.next_retry_at = retry["next_retry_at"]
            job.last_error = str(exc)
            job.updated_at = datetime.now(timezone.utc)
            self.repo.save_job(job)

            self.repo.create_execution(
                ReportDeliveryExecution(
                    outbound_job_id=job.id,
                    provider=settings.EMAIL_PROVIDER,
                    execution_state="failed",
                    duration_ms=duration_ms,
                    error_code=failure["reason_code"],
                    error_message=str(exc),
                    execution_metadata={},
                )
            )

            if job.state == "failed_terminal":
                RuntimeRecoveryService(self.db).check_and_dead_letter(job)

            return {"job_id": str(job.id), "state": job.state, "duration_ms": duration_ms}

    def poll_and_process(self, recipient_resolver, *, worker_partition: str, environment: str) -> list[dict]:
        jobs = self.repo.list_queued_jobs(
            limit=settings.OUTBOUND_MAX_BATCH_SIZE,
            environment=environment,
            partition_key=worker_partition,
        )
        results = []

        for job in jobs:
            if not is_partition_match(job_partition=job.partition_key, worker_partition=worker_partition):
                results.append({"job_id": str(job.id), "state": "partition_skipped"})
                continue

            recipients = recipient_resolver(job.group_code)
            if not recipients:
                results.append({"job_id": str(job.id), "state": "no_recipients"})
                continue

            results.append(self.process_job(job, recipients))

        return results
