from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.repositories.server_repository import ServerRepository
from app.schemas.server import ServerDetailRead, ServerRead
from app.services.server_detail_service import ServerDetailService

router = APIRouter(prefix="/servers", tags=["servers"])


@router.get("/", response_model=list[ServerRead])
def list_servers(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[ServerRead]:
    repo = ServerRepository(db)
    servers = repo.list_servers(limit=limit, offset=offset)
    return list(servers)


@router.get("/{server_id}", response_model=ServerDetailRead)
def get_server_detail(
    server_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> ServerDetailRead:
    service = ServerDetailService(db)
    data = service.get_server_detail(server_id)
    return ServerDetailRead.model_validate(data)
