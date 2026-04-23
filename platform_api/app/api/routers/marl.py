from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.core.config import settings
from app.marl.contracts.marl_command import MarlShadowRunRequest, MarlTrainRequest
from app.marl.testing.payload_generator import build_marl_job_payload
from app.runtime.partitioning.partition_strategy import build_partition
from app.runtime.queues.base_queue import BaseQueue
from app.services.marl_service import MarlService

router = APIRouter(prefix="/marl", tags=["marl"])


@router.get("/overview")
def get_marl_overview(db: Session = Depends(get_db)) -> dict:
    service = MarlService(db)
    return service.list_overview()


@router.post("/run")
def run_marl_cycle(
    exploration_rate: float = Query(default=0.1, ge=0.0, le=1.0),
    mode: str = Query(default="shadow"),
    db: Session = Depends(get_db),
) -> dict:
    service = MarlService(db)
    return service.run_cycle(exploration_rate=exploration_rate, mode=mode)


@router.post("/train")
def train_marl_policy(payload: MarlTrainRequest, db: Session = Depends(get_db)) -> dict:
    queue = BaseQueue(db)
    job_id = uuid.uuid4()
    partition_key = build_partition(settings.APP_ENV, "marl", 2)
    job_payload = build_marl_job_payload(
        job_type="marl_train",
        environment=payload.environment,
        partition_key=partition_key,
        anchors={
            "analysis_id": job_id,
            "scenario_id": job_id,
            "workspace_id": job_id,
            "job_id": job_id,
        },
        input_payload={
            "payload": {
                "policy_name": payload.policy_name,
                "dataset_version": payload.dataset_version,
                "environment": payload.environment,
                "parameters": payload.parameters,
            }
        },
        metadata={"requested_by": "local-admin", "priority": 2},
        job_id=job_id,
    )
    queue.enqueue(
        job_type=job_payload["job_type"],
        payload=job_payload,
        partition_key=partition_key,
        priority=job_payload["metadata"]["priority"],
        environment=payload.environment,
    )
    return {"job_id": str(job_id), "status": "queued"}


@router.post("/shadow-run")
def shadow_run_marl(payload: MarlShadowRunRequest, db: Session = Depends(get_db)) -> dict:
    queue = BaseQueue(db)
    job_id = uuid.uuid4()
    partition_key = build_partition(settings.APP_ENV, "marl", 2)
    job_payload = build_marl_job_payload(
        job_type="marl_shadow",
        environment=settings.APP_ENV,
        partition_key=partition_key,
        anchors={
            "analysis_id": payload.analysis_id or job_id,
            "scenario_id": payload.scenario_id or job_id,
            "workspace_id": job_id,
            "job_id": job_id,
        },
        input_payload={
            "payload": {
                "analysis_id": payload.analysis_id,
                "scenario_id": payload.scenario_id,
                "policy_version_id": payload.policy_version_id,
            }
        },
        metadata={"requested_by": "local-admin", "priority": 2},
        job_id=job_id,
    )
    queue.enqueue(
        job_type=job_payload["job_type"],
        payload=job_payload,
        partition_key=partition_key,
        priority=job_payload["metadata"]["priority"],
        environment=settings.APP_ENV,
    )
    return {"job_id": str(job_id), "status": "queued"}


@router.post("/recommendations/run")
def run_marl_recommendations(
    analysis_id: str | None = Query(default=None),
    scenario_id: str | None = Query(default=None),
    policy_version_id: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict:
    queue = BaseQueue(db)
    job_id = uuid.uuid4()
    partition_key = build_partition(settings.APP_ENV, "marl", 2)
    job_payload = build_marl_job_payload(
        job_type="marl_recommendation",
        environment=settings.APP_ENV,
        partition_key=partition_key,
        anchors={
            "analysis_id": analysis_id or job_id,
            "scenario_id": scenario_id or job_id,
            "workspace_id": job_id,
            "job_id": job_id,
        },
        input_payload={
            "payload": {
                "analysis_id": analysis_id,
                "scenario_id": scenario_id,
                "policy_version_id": policy_version_id,
            }
        },
        metadata={"requested_by": "local-admin", "priority": 3},
        job_id=job_id,
    )
    queue.enqueue(
        job_type=job_payload["job_type"],
        payload=job_payload,
        partition_key=partition_key,
        priority=job_payload["metadata"]["priority"],
        environment=settings.APP_ENV,
    )
    return {"job_id": str(job_id), "status": "queued"}


@router.get("/recommendations")
def list_marl_recommendations(
    status: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[dict]:
    service = MarlService(db)
    return service.list_recommendations(status=status, limit=limit)


@router.get("/jobs/{job_id}")
def get_marl_job_status(job_id: uuid.UUID, db: Session = Depends(get_db)) -> dict:
    queue = BaseQueue(db)
    job = queue.get_job(job_id)
    if job is None:
        return {"status": "not_found"}
    return {
        "id": str(job["id"]),
        "job_type": job["job_type"],
        "status": job["status"],
        "priority": job["priority"],
        "partition_key": job["partition_key"],
        "environment": job["environment"],
        "retry_count": job["retry_count"],
        "error_message": job["error_message"],
        "created_at": job["created_at"].isoformat() if job["created_at"] else None,
        "started_at": job["started_at"].isoformat() if job["started_at"] else None,
        "finished_at": job["finished_at"].isoformat() if job["finished_at"] else None,
    }


@router.get("/shadow/latest")
def get_latest_shadow_comparison(db: Session = Depends(get_db)) -> dict | None:
    service = MarlService(db)
    return service.get_latest_shadow_comparison()


@router.post("/policies/{policy_version_id}/promote")
def promote_marl_policy(
    policy_version_id: uuid.UUID,
    actor: str | None = Query(default="local-admin"),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict:
    service = MarlService(db)
    result = service.promote_policy(policy_version_id, actor, note)
    if result is None:
        raise HTTPException(status_code=404, detail="MARL policy version not found")
    return result


@router.post("/snapshots/{snapshot_id}/approve")
def approve_marl_snapshot(
    snapshot_id: uuid.UUID,
    actor: str | None = Query(default="local-admin"),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict:
    service = MarlService(db)
    result = service.approve_snapshot(snapshot_id, actor, note)
    if result is None:
        raise HTTPException(status_code=404, detail="MARL snapshot not found")
    return result


@router.post("/snapshots/{snapshot_id}/reject")
def reject_marl_snapshot(
    snapshot_id: uuid.UUID,
    actor: str | None = Query(default="local-admin"),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict:
    service = MarlService(db)
    result = service.reject_snapshot(snapshot_id, actor, note)
    if result is None:
        raise HTTPException(status_code=404, detail="MARL snapshot not found")
    return result
