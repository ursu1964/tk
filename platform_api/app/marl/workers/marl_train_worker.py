from __future__ import annotations

from sqlalchemy.orm import Session

from app.services.marl_service import MarlService


def run_marl_training(db: Session) -> dict:
    service = MarlService(db)
    return service.train_policy(
        policy_name="topology_marl_v1",
        dataset_version="local_snapshot_v1",
        environment="local",
        parameters={"episodes": 10, "gamma": 0.95, "epsilon": 0.1},
    )

