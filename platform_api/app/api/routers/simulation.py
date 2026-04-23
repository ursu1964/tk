from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, get_tenant_id
from app.schemas.simulation import (
    SimulationCompareRead,
    SimulationPolicyTestRead,
    SimulationRunRead,
    SimulationRunRequest,
)
from app.simulation.service import SimulationService

router = APIRouter(prefix="/simulation", tags=["simulation"])


@router.post("/run", response_model=SimulationRunRead)
def run_simulation(
    payload: SimulationRunRequest,
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db),
) -> SimulationRunRead:
    service = SimulationService(db, tenant_id=tenant_id)
    return SimulationRunRead(**service.run(**payload.model_dump()))


@router.post("/scenario", response_model=SimulationRunRead)
def run_scenario(
    payload: SimulationRunRequest,
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db),
) -> SimulationRunRead:
    service = SimulationService(db, tenant_id=tenant_id)
    return SimulationRunRead(**service.run(**payload.model_dump()))


@router.get("/results/{run_id}", response_model=SimulationRunRead)
def get_results(
    run_id: uuid.UUID,
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db),
) -> SimulationRunRead:
    service = SimulationService(db, tenant_id=tenant_id)
    result = service.get_run(run_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Simulation run not found")
    return SimulationRunRead(**result)


@router.post("/policy-test", response_model=SimulationPolicyTestRead)
def policy_test(
    payload: SimulationRunRequest,
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db),
) -> SimulationPolicyTestRead:
    service = SimulationService(db, tenant_id=tenant_id)
    return SimulationPolicyTestRead(**service.test_policy(**payload.model_dump()))


@router.post("/test-policy", response_model=SimulationPolicyTestRead)
def test_policy_alias(
    payload: SimulationRunRequest,
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db),
) -> SimulationPolicyTestRead:
    service = SimulationService(db, tenant_id=tenant_id)
    return SimulationPolicyTestRead(**service.test_policy(**payload.model_dump()))


@router.get("/compare", response_model=SimulationCompareRead)
def compare(
    baseline_id: uuid.UUID,
    policy_id: uuid.UUID | None = Query(default=None),
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db),
) -> SimulationCompareRead:
    service = SimulationService(db, tenant_id=tenant_id)
    result = service.compare(baseline_id, policy_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Simulation run not found")
    return SimulationCompareRead(**result)
