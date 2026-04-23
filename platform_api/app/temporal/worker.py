from __future__ import annotations

import asyncio
import time

from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


async def _run_temporal_worker() -> None:
    try:  # pragma: no cover - optional dependency scaffold
        from temporalio.client import Client
        from temporalio.worker import Worker
        from app.temporal.activities.actions import execute_action
        from app.temporal.activities.analytics import get_metrics, run_analytics
        from app.temporal.activities.autonomy import (
            create_approval_request,
            record_approval_decision,
            run_autonomy,
        )
        from app.temporal.activities.commands import interpret_command
        from app.temporal.activities.incidents import import_alert
        from app.temporal.activities.notifications import format_response, send_notification
        from app.temporal.activities.simulation import run_simulation
        from app.temporal.workflows.approval_workflow import ApprovalWorkflow
        from app.temporal.workflows.alert_workflow import AlertToIncidentWorkflow
        from app.temporal.workflows.voice_workflow import VoiceCommandWorkflow
    except ImportError as exc:  # pragma: no cover - optional dependency scaffold
        logger.warning("temporal worker disabled or SDK missing; idling: %s", exc)
        while True:
            time.sleep(60)
        return

    client = await Client.connect(settings.TEMPORAL_HOST, namespace=settings.TEMPORAL_NAMESPACE)
    worker = Worker(
        client,
        task_queue=settings.TEMPORAL_TASK_QUEUE,
        workflows=[AlertToIncidentWorkflow, ApprovalWorkflow, VoiceCommandWorkflow],
        activities=[
            import_alert,
            run_analytics,
            get_metrics,
            run_autonomy,
            create_approval_request,
            record_approval_decision,
            execute_action,
            send_notification,
            format_response,
            interpret_command,
            run_simulation,
        ],
    )
    logger.info("temporal worker started: task_queue=%s", settings.TEMPORAL_TASK_QUEUE)
    await worker.run()


def run_worker_loop() -> None:
    if not settings.TEMPORAL_ENABLED:
        logger.warning("temporal worker disabled or SDK missing; idling")
        while True:
            time.sleep(60)
        return

    asyncio.run(_run_temporal_worker())


if __name__ == "__main__":
    run_worker_loop()
