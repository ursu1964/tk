from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.mlops import (
    MLOpsBacktestRead,
    MLOpsExperimentRead,
    MLOpsLineageRead,
    MLOpsModelRead,
    MLOpsOverviewRead,
    MLOpsPromotionRead,
    MLOpsRollbackRead,
)
from app.services.mlops_service import MlopsService

router = APIRouter(prefix="/mlops", tags=["mlops"])


@router.post("/train", response_model=dict)
def train_model(db: Session = Depends(get_db)) -> dict:
    service = MlopsService(db)
    return service.train()


@router.get("/experiments", response_model=list[MLOpsExperimentRead])
def list_experiments(db: Session = Depends(get_db)) -> list[MLOpsExperimentRead]:
    service = MlopsService(db)
    return [MLOpsExperimentRead(**item) for item in service.list_experiments()]


@router.get("/models", response_model=list[MLOpsModelRead])
def list_models(db: Session = Depends(get_db)) -> list[MLOpsModelRead]:
    service = MlopsService(db)
    return [MLOpsModelRead(**item) for item in service.list_models()]


@router.get("/backtest/{model_id}", response_model=MLOpsBacktestRead)
def backtest_model(model_id: uuid.UUID, db: Session = Depends(get_db)) -> MLOpsBacktestRead:
    service = MlopsService(db)
    result = service.backtest_model(model_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Model not found")
    return MLOpsBacktestRead(**result)


@router.post("/promote/{model_id}", response_model=MLOpsPromotionRead)
def promote_model(model_id: uuid.UUID, db: Session = Depends(get_db)) -> MLOpsPromotionRead:
    service = MlopsService(db)
    result = service.promote(model_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Model not found")
    return MLOpsPromotionRead(**result)


@router.post("/approve/{approval_id}", response_model=MLOpsPromotionRead)
def approve_model_promotion(
    approval_id: uuid.UUID,
    actor: str | None = Query(default="local-admin"),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> MLOpsPromotionRead:
    service = MlopsService(db)
    result = service.approve_promotion(approval_id, actor, note)
    if result is None:
        raise HTTPException(status_code=404, detail="Approval not found")
    return MLOpsPromotionRead(**result)


@router.post("/reject/{approval_id}", response_model=MLOpsPromotionRead)
def reject_model_promotion(
    approval_id: uuid.UUID,
    actor: str | None = Query(default="local-admin"),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> MLOpsPromotionRead:
    service = MlopsService(db)
    result = service.reject_promotion(approval_id, actor, note)
    if result is None:
        raise HTTPException(status_code=404, detail="Approval not found")
    return MLOpsPromotionRead(**result)


@router.post("/rollback", response_model=MLOpsRollbackRead)
def rollback_model(db: Session = Depends(get_db)) -> MLOpsRollbackRead:
    service = MlopsService(db)
    result = service.rollback()
    if result is None:
        raise HTTPException(status_code=404, detail="No active model found")
    return MLOpsRollbackRead(**result)


@router.get("/lineage/{model_id}", response_model=MLOpsLineageRead)
def get_lineage(model_id: uuid.UUID, db: Session = Depends(get_db)) -> MLOpsLineageRead:
    service = MlopsService(db)
    result = service.get_lineage(model_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Model not found")
    return MLOpsLineageRead(**result)


@router.get("/overview", response_model=MLOpsOverviewRead)
def get_overview(db: Session = Depends(get_db)) -> MLOpsOverviewRead:
    service = MlopsService(db)
    return MLOpsOverviewRead(
        models=[MLOpsModelRead(**item) for item in service.list_models()],
        experiments=[MLOpsExperimentRead(**item) for item in service.list_experiments()],
        approvals=service.list_approvals(),
        rollbacks=service.list_rollbacks(),
    )
