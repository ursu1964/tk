from __future__ import annotations

from datetime import datetime, timezone

from app.models.server import Server


def map_server_record_to_model(data: dict) -> Server:
    return Server(
        hostname=data["hostname"],
        ip_address=data.get("ip_address"),
        environment=data.get("environment"),
        created_at=data.get("created_at") or datetime.now(timezone.utc),
    )
