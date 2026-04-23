from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.ingestion.application_ingestion_service import ApplicationIngestionService
from app.ingestion.server_ingestion_service import ServerIngestionService
from app.schemas.master_data_imports import (
    ApplicationImportRequest,
    ImportSummaryResult,
    ServerImportRequest,
)

router = APIRouter(prefix="/master-data/imports", tags=["master-data-imports"])


@router.post("/servers", response_model=ImportSummaryResult)
def import_servers(
    payload: ServerImportRequest,
    db: Session = Depends(get_db),
) -> ImportSummaryResult:
    service = ServerIngestionService(db)
    try:
        result = service.import_from_csv(payload.file_path)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return ImportSummaryResult(**result)


@router.post("/applications", response_model=ImportSummaryResult)
def import_applications(
    payload: ApplicationImportRequest,
    db: Session = Depends(get_db),
) -> ImportSummaryResult:
    service = ApplicationIngestionService(db)
    try:
        result = service.import_from_csv(payload.file_path)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return ImportSummaryResult(**result)
