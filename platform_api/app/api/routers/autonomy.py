from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.autonomy import (
    AutonomyApprovalRead,
    AutonomyDashboardRead,
    AutonomyDecisionRequest,
    AutonomyHistoryRead,
    AutonomyShadowStatusRead,
)
from app.services.autonomy_service import AutonomyService

router = APIRouter(prefix="/autonomy", tags=["autonomy"])


@router.get("/decisions", response_model=AutonomyDashboardRead)
def get_autonomy_decisions(db: Session = Depends(get_db)) -> AutonomyDashboardRead:
    service = AutonomyService(db)
    return AutonomyDashboardRead(**service.evaluate_decisions())


@router.post("/decision", response_model=AutonomyDashboardRead)
def preview_autonomy_decision(
    payload: AutonomyDecisionRequest,
    db: Session = Depends(get_db),
) -> AutonomyDashboardRead:
    service = AutonomyService(db)
    return AutonomyDashboardRead(**service.preview_decision(context_override=payload.context))


@router.post("/cycle", response_model=AutonomyDashboardRead)
def run_autonomy_cycle(db: Session = Depends(get_db)) -> AutonomyDashboardRead:
    service = AutonomyService(db)
    return AutonomyDashboardRead(**service.run_cycle())


@router.post("/approve/{approval_id}", response_model=AutonomyDashboardRead)
def approve_autonomy_action(
    approval_id: uuid.UUID,
    actor: str | None = Query(default="local-operator"),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> AutonomyDashboardRead:
    service = AutonomyService(db)
    result = service.approve(approval_id, actor, note)
    if result is None:
        raise HTTPException(status_code=404, detail="Approval request not found")
    return AutonomyDashboardRead(**result)


@router.post("/reject/{approval_id}", response_model=AutonomyDashboardRead)
def reject_autonomy_action(
    approval_id: uuid.UUID,
    actor: str | None = Query(default="local-operator"),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> AutonomyDashboardRead:
    service = AutonomyService(db)
    result = service.reject(approval_id, actor, note)
    if result is None:
        raise HTTPException(status_code=404, detail="Approval request not found")
    return AutonomyDashboardRead(**result)


@router.get("/approvals", response_model=list[AutonomyApprovalRead])
def list_pending_approvals(db: Session = Depends(get_db)) -> list[AutonomyApprovalRead]:
    service = AutonomyService(db)
    return [AutonomyApprovalRead(**item) for item in service.list_pending_approvals()]


@router.get("/history", response_model=AutonomyHistoryRead)
def get_autonomy_history(
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> AutonomyHistoryRead:
    service = AutonomyService(db)
    return AutonomyHistoryRead(**service.get_history(limit=limit))


@router.get("/shadow/status", response_model=AutonomyShadowStatusRead)
def get_shadow_status(
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> AutonomyShadowStatusRead:
    service = AutonomyService(db)
    return AutonomyShadowStatusRead(**service.get_shadow_status(limit=limit))
