from __future__ import annotations

from app.core.config import settings
from app.core.database import SessionLocal
from app.runtime.partitioning.partition_strategy import build_partition
from app.runtime.workers.base_worker import BaseWorker
from app.services.marl_service import MarlService


class MarlWorker(BaseWorker):
    def process(self, job, db):
        payload = job.get("payload") or {}
        input_payload = payload.get("input") or {}
        job_input = input_payload.get("payload") or {}
        anchors = payload.get("anchors") or {}
        service = MarlService(db)

        if job["job_type"] == "marl_train":
            service.train_policy(
                policy_name=str(job_input.get("policy_name") or "topology_marl_v1"),
                dataset_version=str(job_input.get("dataset_version") or "local_snapshot_v1"),
                environment=str(job_input.get("environment") or job.get("environment") or "local"),
                parameters=dict(job_input.get("parameters") or {}),
            )
            return

        if job["job_type"] == "marl_shadow":
            service.shadow_run(
                analysis_id=job_input.get("analysis_id") or anchors.get("analysis_id"),
                scenario_id=job_input.get("scenario_id") or anchors.get("scenario_id"),
                policy_version_id=job_input.get("policy_version_id"),
            )
            return

        if job["job_type"] == "marl_recommendation":
            service.generate_recommendations(
                analysis_id=job_input.get("analysis_id") or anchors.get("analysis_id"),
                scenario_id=job_input.get("scenario_id") or anchors.get("scenario_id"),
                policy_version_id=job_input.get("policy_version_id"),
            )
            return

        raise ValueError(f"Unsupported MARL job_type={job['job_type']}")


def run_worker_loop() -> None:
    worker = MarlWorker(SessionLocal, build_partition(settings.APP_ENV, "marl", 2))
    worker.run()


if __name__ == "__main__":
    run_worker_loop()
