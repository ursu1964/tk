from __future__ import annotations

from app.core.database import SessionLocal
from app.runtime.partitioning.partition_strategy import build_partition
from app.runtime.workers.analytics_worker import AnalyticsWorker


def run_worker_loop() -> None:
    worker = AnalyticsWorker(SessionLocal, build_partition("prod", "analytics", 2))
    worker.run()


if __name__ == "__main__":
    run_worker_loop()
