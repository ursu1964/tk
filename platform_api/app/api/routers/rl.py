from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, get_tenant_id
from app.ai.rl.dataset import build_real_training_dataset
from app.ai.rl.training_service import train_from_real_dataset
from app.schemas.rl import RLTrainRead, RLTrainRequest

router = APIRouter(prefix="/rl", tags=["rl"])


@router.post("/train", response_model=RLTrainRead)
def train_rl(
    payload: RLTrainRequest,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
) -> RLTrainRead:
    result = train_from_real_dataset(db, tenant_id=payload.tenant_id or tenant_id, limit=payload.limit, epochs=payload.epochs)
    return RLTrainRead(**result)


@router.get("/dataset")
def preview_rl_dataset(
    limit: int = 20,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
) -> dict:
    samples = build_real_training_dataset(db=db, tenant_id=tenant_id, limit=limit)
    return {
        "tenant_id": tenant_id,
        "dataset_size": len(samples),
        "samples": samples,
    }
