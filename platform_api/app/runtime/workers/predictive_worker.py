from __future__ import annotations

from uuid import UUID

from app.core.config import settings
from app.core.database import SessionLocal
from app.runtime.partitioning.partition_strategy import build_partition
from app.runtime.workers.base_worker import BaseWorker
from app.services.predictive_service import PredictiveService


class PredictiveWorker(BaseWorker):
    def process(self, job, db):
        payload = job.get("payload") or {}
        run_id = payload.get("predictive_run_id")
        if not run_id:
            raise ValueError("Predictive job missing predictive_run_id")
        service = PredictiveService(db, tenant_id=job.get("tenant_id") or self.partition_key.split(":")[0])
        service.complete_run(UUID(str(run_id)))


def run_worker_loop() -> None:
    worker = PredictiveWorker(SessionLocal, build_partition(settings.APP_ENV, "predictive", 2))
    worker.run()

