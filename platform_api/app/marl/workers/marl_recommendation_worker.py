from __future__ import annotations

from sqlalchemy.orm import Session

from app.services.marl_service import MarlService


def list_marl_recommendations(db: Session, *, status: str | None = None, limit: int = 20) -> list[dict]:
    service = MarlService(db)
    return service.list_recommendations(status=status, limit=limit)

