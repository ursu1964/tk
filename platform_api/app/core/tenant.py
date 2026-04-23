from __future__ import annotations

from app.core.config import settings


def default_tenant_id() -> str:
    return settings.DEFAULT_TENANT_ID
