from __future__ import annotations

import time

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.logging import get_logger
from app.domain.reporting.execution_worker import resolve_recipients
from app.services.report_execution_service import ReportExecutionService

logger = get_logger(__name__)


def run_worker_loop() -> None:
    if not settings.OUTBOUND_WORKER_ENABLED:
        logger.info("outbound worker disabled")
        return

    logger.info("outbound worker started")
    while True:
        db = SessionLocal()
        try:
            service = ReportExecutionService(db)
            try:
                results = service.poll_and_process(
                    resolve_recipients,
                    worker_partition=settings.OUTBOUND_WORKER_PARTITION,
                    environment=settings.OUTBOUND_WORKER_ENVIRONMENT,
                )
                logger.info("outbound worker batch processed: %s", results)
            except Exception:
                logger.exception("outbound worker batch failed")
        finally:
            db.close()

        time.sleep(settings.OUTBOUND_POLL_INTERVAL_SECONDS)
