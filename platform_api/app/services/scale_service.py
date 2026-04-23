from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import settings
from app.domain.reporting.scale_readiness import build_scale_readiness
from app.domain.reporting.scale_runbook import build_scale_runbook
from app.domain.reporting.worker_topology import build_worker_topology
from app.models.report_outbound_job import ReportOutboundJob
from app.repositories.report_outbound_repository import ReportOutboundRepository
from app.repositories.runtime_repository import RuntimeRepository


class ScaleService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.outbound_repo = ReportOutboundRepository(db)
        self.runtime_repo = RuntimeRepository(db)

    def _queue_partition_payload(self, jobs) -> list[dict]:
        counts: dict[tuple[str, str], dict] = {}
        for job in jobs:
            key = (job.partition_key, job.environment)
            entry = counts.setdefault(
                key,
                {
                    "partition_key": job.partition_key,
                    "queued_jobs": 0,
                    "retryable_jobs": 0,
                    "environment": job.environment,
                },
            )
            if job.state in {"queued", "sending"}:
                entry["queued_jobs"] += 1
            if job.state == "failed_retryable":
                entry["retryable_jobs"] += 1
        return list(counts.values())

    def get_scale_plane(self) -> dict:
        jobs = self.db.query(ReportOutboundJob).order_by(ReportOutboundJob.created_at.desc()).all()
        worker_jobs = [
            job
            for job in jobs
            if job.environment == settings.OUTBOUND_WORKER_ENVIRONMENT
            and (settings.OUTBOUND_WORKER_PARTITION in {"", "all"} or job.partition_key == settings.OUTBOUND_WORKER_PARTITION)
        ]
        foreign_jobs = [job for job in jobs if job.environment != settings.OUTBOUND_WORKER_ENVIRONMENT]
        environment_separation = {
            "current_environment": settings.APP_ENV,
            "worker_environment": settings.OUTBOUND_WORKER_ENVIRONMENT,
            "foreign_environment_jobs": len(foreign_jobs),
            "safe_to_process": settings.APP_ENV == settings.OUTBOUND_WORKER_ENVIRONMENT,
        }

        worker_topology = build_worker_topology(
            environment=settings.OUTBOUND_WORKER_ENVIRONMENT,
            worker_partition=settings.OUTBOUND_WORKER_PARTITION,
            partitions=settings.OUTBOUND_WORKER_PARTITIONS,
            worker_id=f"{settings.APP_ENV}:{settings.OUTBOUND_WORKER_PARTITION}",
        )

        scale_readiness = build_scale_readiness(
            db_ok=self.runtime_repo.check_db(),
            worker_enabled=settings.OUTBOUND_WORKER_ENABLED,
            partition_ok=bool(settings.OUTBOUND_WORKER_PARTITION),
            env_ok=settings.APP_ENV == settings.OUTBOUND_WORKER_ENVIRONMENT,
            runbook_ok=True,
        )

        return {
            "worker_topology": worker_topology,
            "queue_partitions": self._queue_partition_payload(worker_jobs),
            "environment_separation": environment_separation,
            "runbook": build_scale_runbook(),
            "readiness": scale_readiness,
        }
