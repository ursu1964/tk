from __future__ import annotations

from datetime import datetime, timezone

from app.models.application import Application


def map_application_record_to_model(data: dict) -> Application:
    return Application(
        name=data["name"],
        tier=data.get("tier"),
        owner=data.get("owner"),
        created_at=data.get("created_at") or datetime.now(timezone.utc),
    )
