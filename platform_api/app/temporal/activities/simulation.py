from __future__ import annotations

from app.core.database import SessionLocal
from app.simulation.service import SimulationService


def run_simulation(payload: dict) -> dict:
    db = SessionLocal()
    try:
        service = SimulationService(db)
        return service.run(
            scenario_code=str(payload.get("scenario_code", "degradation")),
            steps=int(payload.get("steps", 20)),
            chaos_intensity=float(payload.get("chaos_intensity", 0.5)),
        )
    finally:
        db.close()
