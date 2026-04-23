from __future__ import annotations

from sqlalchemy.orm import Session

from app.services.marl_service import MarlService


def run_marl_shadow(db: Session, analysis_id: str | None = None, scenario_id: str | None = None) -> dict:
    service = MarlService(db)
    return service.shadow_run(
        analysis_id=analysis_id,
        scenario_id=scenario_id,
        policy_version_id=None,
    )

