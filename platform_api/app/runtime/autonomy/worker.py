from __future__ import annotations

from app.core.database import SessionLocal
from app.services.autonomy_service import AutonomyService


def run_autonomy_cycle(db_factory: callable = SessionLocal) -> dict:
    db = db_factory()
    try:
        service = AutonomyService(db)
        return service.run_cycle(actor="system")
    finally:
        db.close()
