from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas.autonomy_ml import (
    AutonomyMlDashboardRead,
    AutonomyMlForecastRead,
    AutonomyMlHistoryRead,
)
from app.schemas.predictive import PredictiveRunJobRead, PredictiveRunRead, PredictiveRunRequest
from app.services.autonomy_ml_service import AutonomyMlService
from app.services.predictive_service import PredictiveService
from app.services.topology_intelligence_service import TopologyIntelligenceService

router = APIRouter(prefix="/ml", tags=["ml"])


@router.get("/dashboard", response_model=AutonomyMlDashboardRead)
def get_ml_dashboard(db: Session = Depends(get_db)) -> AutonomyMlDashboardRead:
    service = AutonomyMlService(db)
    return AutonomyMlDashboardRead(**service.build_insights(record=False))


@router.post("/recompute", response_model=AutonomyMlDashboardRead)
def recompute_ml_dashboard(db: Session = Depends(get_db)) -> AutonomyMlDashboardRead:
    service = AutonomyMlService(db)
    return AutonomyMlDashboardRead(**service.build_insights(record=True))


@router.get("/forecast", response_model=AutonomyMlForecastRead)
def get_ml_forecast(db: Session = Depends(get_db)) -> AutonomyMlForecastRead:
    service = AutonomyMlService(db)
    return AutonomyMlForecastRead(**service.build_forecast())


@router.get("/history", response_model=AutonomyMlHistoryRead)
def get_ml_history(db: Session = Depends(get_db)) -> AutonomyMlHistoryRead:
    service = AutonomyMlService(db)
    return AutonomyMlHistoryRead(**service.list_history())


@router.get("/graph")
def get_ml_graph(db: Session = Depends(get_db)) -> dict:
    service = TopologyIntelligenceService(db)
    return service.learn()


@router.post("/predictive", response_model=PredictiveRunRead)
def run_predictive(
    payload: PredictiveRunRequest,
    db: Session = Depends(get_db),
) -> PredictiveRunRead:
    service = PredictiveService(db)
    return PredictiveRunRead(**service.run(**payload.model_dump()))


@router.post("/predictive/async", response_model=PredictiveRunJobRead)
def queue_predictive(
    payload: PredictiveRunRequest,
    db: Session = Depends(get_db),
) -> PredictiveRunJobRead:
    service = PredictiveService(db)
    return PredictiveRunJobRead(**service.queue_run(**payload.model_dump()))


@router.get("/predictive/jobs/{job_id}", response_model=PredictiveRunJobRead)
def get_predictive_job_status(
    job_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> PredictiveRunJobRead:
    service = PredictiveService(db)
    result = service.get_job_status(job_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Predictive job not found")
    return PredictiveRunJobRead(**result)


@router.get("/predictive/jobs/{job_id}/result", response_model=PredictiveRunRead)
def get_predictive_job_result(
    job_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> PredictiveRunRead:
    service = PredictiveService(db)
    result = service.get_run(job_id)
    if result is None:
        raise HTTPException(status_code=409, detail="Predictive job not completed")
    return PredictiveRunRead(**result)


@router.get("/predictive/history", response_model=list[PredictiveRunRead])
def list_predictive_history(
    incident_id: str | None = None,
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
) -> list[PredictiveRunRead]:
    service = PredictiveService(db)
    return [PredictiveRunRead(**row) for row in service.list_runs(incident_id=incident_id, limit=limit, offset=offset)]


@router.get("/predictive/incident/{incident_id}", response_model=PredictiveRunRead)
def get_latest_predictive_for_incident(
    incident_id: str,
    db: Session = Depends(get_db),
) -> PredictiveRunRead:
    service = PredictiveService(db)
    result = service.get_latest_run_for_incident(incident_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Predictive run not found")
    return PredictiveRunRead(**result)


@router.get("/predictive/{run_id}", response_model=PredictiveRunRead)
def get_predictive_run(
    run_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> PredictiveRunRead:
    service = PredictiveService(db)
    result = service.get_run(run_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Predictive run not found")
    return PredictiveRunRead(**result)
