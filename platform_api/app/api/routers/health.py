from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.domain.reporting import build_production_runbook
from app.services.deployment_rehearsal_service import DeploymentRehearsalService
from app.services.promotion_gate_service import PromotionGateService
from app.services.self_healing_service import SelfHealingService
from app.services.scale_service import ScaleService
from app.services.runtime_health_service import RuntimeHealthService

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live")
def health_live() -> dict[str, bool]:
    return {"live": True}


@router.get("/ready")
def health_ready(db: Session = Depends(get_db)):
    service = RuntimeHealthService(db)
    return service.get_ready()


@router.get("/deps")
def health_deps(db: Session = Depends(get_db)):
    service = RuntimeHealthService(db)
    return service.get_ready()


@router.get("/deployment-readiness")
def deployment_readiness(db: Session = Depends(get_db)):
    service = RuntimeHealthService(db)
    return service.get_deployment_readiness()


@router.get("/rehearsal")
def deployment_rehearsal():
    service = DeploymentRehearsalService()
    return service.get_rehearsal()


@router.get("/rollout-rehearsal")
def rollout_rehearsal():
    service = DeploymentRehearsalService()
    return service.get_rollout_rehearsal()


@router.get("/live-rollout")
def live_rollout_proof():
    service = DeploymentRehearsalService()
    return service.get_live_rollout_proof()


@router.get("/verification")
def production_verification(db: Session = Depends(get_db)):
    service = RuntimeHealthService(db)
    return service.get_production_verification()


@router.get("/promotion-gate")
def promotion_gate(db: Session = Depends(get_db)):
    service = PromotionGateService(db)
    return service.get_promotion_gate()


@router.get("/self-healing")
def self_healing(db: Session = Depends(get_db)):
    service = SelfHealingService(db)
    return service.get_self_healing_report()


@router.get("/observability")
def observability_verification(db: Session = Depends(get_db)):
    service = RuntimeHealthService(db)
    return service.get_observability_verification()


@router.get("/scale")
def health_scale(db: Session = Depends(get_db)):
    service = ScaleService(db)
    return service.get_scale_plane()


@router.get("/runbook")
def health_runbook() -> dict:
    return build_production_runbook()
