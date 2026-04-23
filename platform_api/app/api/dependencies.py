from __future__ import annotations

from collections.abc import Generator

from fastapi import Header, Query
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.config import settings


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_tenant_id(
    tenant_id: str | None = Query(default=None),
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
) -> str:
    resolved = tenant_id or x_tenant_id or settings.DEFAULT_TENANT_ID
    return resolved.strip() or settings.DEFAULT_TENANT_ID
