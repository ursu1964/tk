from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.evolution import (
    EvolutionEvaluateRequest,
    EvolutionKillSwitchRead,
    EvolutionOverviewRead,
    EvolutionSuggestionRead,
)
from app.evolution.service import EvolutionService

router = APIRouter(prefix="/evolution", tags=["evolution"])


@router.post("/evaluate", response_model=EvolutionOverviewRead)
def evaluate_evolution(payload: EvolutionEvaluateRequest, db: Session = Depends(get_db)) -> EvolutionOverviewRead:
    service = EvolutionService(db)
    result = service.evaluate_strategies(**payload.model_dump())
    return EvolutionOverviewRead(**service.list_overview())


@router.post("/run", response_model=EvolutionOverviewRead)
def run_evolution(payload: EvolutionEvaluateRequest, db: Session = Depends(get_db)) -> EvolutionOverviewRead:
    service = EvolutionService(db)
    service.run(**payload.model_dump())
    return EvolutionOverviewRead(**service.list_overview())


@router.get("/overview", response_model=EvolutionOverviewRead)
def get_evolution_overview(db: Session = Depends(get_db)) -> EvolutionOverviewRead:
    service = EvolutionService(db)
    return EvolutionOverviewRead(**service.list_overview())


@router.get("/strategies", response_model=EvolutionOverviewRead)
def get_evolution_strategies(db: Session = Depends(get_db)) -> EvolutionOverviewRead:
    service = EvolutionService(db)
    return EvolutionOverviewRead(**service.list_overview())


@router.get("/logs", response_model=EvolutionOverviewRead)
def get_evolution_logs(db: Session = Depends(get_db)) -> EvolutionOverviewRead:
    service = EvolutionService(db)
    return EvolutionOverviewRead(**service.list_overview())


@router.get("/suggestions", response_model=EvolutionOverviewRead)
def get_evolution_suggestions(db: Session = Depends(get_db)) -> EvolutionOverviewRead:
    service = EvolutionService(db)
    return EvolutionOverviewRead(**service.list_overview())


@router.post("/suggestions/{suggestion_id}/approve")
def approve_suggestion(
    suggestion_id: uuid.UUID,
    actor: str | None = Query(default="local-admin"),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict:
    service = EvolutionService(db)
    result = service.approve_suggestion(suggestion_id, actor, note)
    if result is None:
        raise HTTPException(status_code=404, detail="Suggestion not found")
    return result


@router.post("/suggestions/{suggestion_id}/reject")
def reject_suggestion(
    suggestion_id: uuid.UUID,
    actor: str | None = Query(default="local-admin"),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict:
    service = EvolutionService(db)
    result = service.reject_suggestion(suggestion_id, actor, note)
    if result is None:
        raise HTTPException(status_code=404, detail="Suggestion not found")
    return result


@router.post("/kill-switch", response_model=EvolutionKillSwitchRead)
def evolution_kill_switch(db: Session = Depends(get_db)) -> EvolutionKillSwitchRead:
    service = EvolutionService(db)
    return EvolutionKillSwitchRead(**service.kill_switch())
