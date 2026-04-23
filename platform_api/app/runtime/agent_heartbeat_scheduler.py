from __future__ import annotations

import time

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.logging import get_logger
from app.agents.coordinator import Coordinator

logger = get_logger(__name__)


def run_scheduler_loop() -> None:
    if not settings.AGENT_HEARTBEAT_ENABLED:
        logger.info("agent heartbeat scheduler disabled")
        return

    logger.info("agent heartbeat scheduler started")
    while True:
        db = SessionLocal()
        try:
            coordinator = Coordinator(db)
            coordinator.ping()
            logger.info("agent heartbeats refreshed")
        except Exception:
            logger.exception("agent heartbeat refresh failed")
        finally:
            db.close()

        time.sleep(max(30, settings.AGENT_HEARTBEAT_INTERVAL_SECONDS))


if __name__ == "__main__":
    run_scheduler_loop()
