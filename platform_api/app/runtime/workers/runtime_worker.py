from __future__ import annotations

from app.core.config import settings
from app.core.database import SessionLocal
from app.runtime.execution.pipeline_runner import run_pipeline_for_job
from app.runtime.workers.base_worker import BaseWorker


class RuntimeWorker(BaseWorker):
    def process(self, job, db):
        run_pipeline_for_job(db, job)


def run_worker_loop() -> None:
    worker = RuntimeWorker(SessionLocal, "all")
    worker.run()


if __name__ == "__main__":
    run_worker_loop()

