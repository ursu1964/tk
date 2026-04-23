from __future__ import annotations

import time

from app.runtime.partitioning.partition_strategy import build_partition
from app.runtime.queues.base_queue import BaseQueue


def scheduler_loop(db_factory) -> None:
    while True:
        db = db_factory()
        try:
            queue = BaseQueue(db)
            queue.enqueue(
                job_type="analytics",
                payload={"type": "daily"},
                partition_key=build_partition("prod", "analytics", 2),
                environment="prod",
                priority=2,
            )
        finally:
            db.close()

        time.sleep(3600)
