from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, get_tenant_id
from app.models.tenant import Tenant
from app.repositories.tenant_repository import TenantRepository
from app.schemas.tenant import TenantCreate, TenantRead, TenantSummaryRead, TenantUpdate

router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.get("/", response_model=list[TenantRead])
def list_tenants(db: Session = Depends(get_db)) -> list[TenantRead]:
    repo = TenantRepository(db)
    return [TenantRead.model_validate(item) for item in repo.list()]


@router.get("/current", response_model=TenantRead)
def get_current_tenant(
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db),
) -> TenantRead:
    repo = TenantRepository(db)
    tenant = repo.get(tenant_id)
    if tenant is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    return TenantRead.model_validate(tenant)


@router.get("/{tenant_id}", response_model=TenantRead)
def get_tenant(tenant_id: str, db: Session = Depends(get_db)) -> TenantRead:
    repo = TenantRepository(db)
    tenant = repo.get(tenant_id)
    if tenant is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    return TenantRead.model_validate(tenant)


@router.post("/", response_model=TenantRead, status_code=status.HTTP_201_CREATED)
def create_tenant(payload: TenantCreate, db: Session = Depends(get_db)) -> TenantRead:
    repo = TenantRepository(db)
    if repo.get(payload.tenant_id) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tenant already exists")
    now = datetime.now(timezone.utc)
    row = Tenant(
        tenant_id=payload.tenant_id,
        display_name=payload.display_name,
        environment=payload.environment,
        status=payload.status,
        config=payload.config.model_dump(),
        notes=payload.notes,
        created_at=now,
        updated_at=now,
    )
    created = repo.upsert(row)
    return TenantRead.model_validate(created)


@router.put("/{tenant_id}", response_model=TenantRead)
def update_tenant(
    tenant_id: str,
    payload: TenantUpdate,
    db: Session = Depends(get_db),
) -> TenantRead:
    repo = TenantRepository(db)
    existing = repo.get(tenant_id)
    if existing is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    updated = Tenant(
        tenant_id=tenant_id,
        display_name=payload.display_name or existing.display_name,
        environment=payload.environment or existing.environment,
        status=payload.status or existing.status,
        config=(payload.config.model_dump() if payload.config is not None else (existing.config or {})),
        notes=payload.notes if payload.notes is not None else existing.notes,
        created_at=existing.created_at,
        updated_at=datetime.now(timezone.utc),
    )
    saved = repo.upsert(updated)
    return TenantRead.model_validate(saved)


@router.get("/{tenant_id}/summary", response_model=TenantSummaryRead)
def tenant_summary(tenant_id: str, db: Session = Depends(get_db)) -> TenantSummaryRead:
    repo = TenantRepository(db)
    summary = repo.summary(tenant_id)
    if summary is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    return TenantSummaryRead.model_validate(summary)
