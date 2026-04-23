from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.repositories.application_repository import ApplicationRepository
from app.schemas.application import ApplicationDetailRead, ApplicationRead
from app.services.application_detail_service import ApplicationDetailService

router = APIRouter(prefix="/applications", tags=["applications"])


@router.get("/", response_model=list[ApplicationRead])
def list_applications(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[ApplicationRead]:
    repo = ApplicationRepository(db)
    applications = repo.list_applications(limit=limit, offset=offset)
    return list(applications)


@router.get("/{application_id}", response_model=ApplicationDetailRead)
def get_application_detail(
    application_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> ApplicationDetailRead:
    service = ApplicationDetailService(db)
    data = service.get_application_detail(application_id)
    return ApplicationDetailRead.model_validate(data)
