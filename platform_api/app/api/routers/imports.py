from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.ingestion.event_ingestion_service import EventIngestionService
from app.ingestion.ingestion_service import IncidentIngestionService
from app.schemas.events_imports import EventImportRequest, EventImportResult
from app.schemas.imports import IncidentImportRequest, IncidentImportResult
from app.services.correlation_linker_service import CorrelationLinkerService

router = APIRouter(prefix="/imports", tags=["imports"])


@router.post("/incidents", response_model=IncidentImportResult)
def import_incidents(
    payload: IncidentImportRequest,
    db: Session = Depends(get_db),
) -> IncidentImportResult:
    service = IncidentIngestionService(db)

    try:
        result = service.import_from_csv(payload.file_path)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return IncidentImportResult(
        file_path=result["file_path"],
        parsed_rows=result["parsed_rows"],
        imported_rows=result["imported_rows"],
        skipped_rows=result["skipped_rows"],
        status=result["status"],
    )


@router.post("/events", response_model=EventImportResult)
def import_events(
    payload: EventImportRequest,
    db: Session = Depends(get_db),
) -> EventImportResult:
    service = EventIngestionService(db)

    try:
        result = service.import_from_csv(payload.file_path)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return EventImportResult(
        file_path=result["file_path"],
        parsed_rows=result["parsed_rows"],
        imported_rows=result["imported_rows"],
        skipped_rows=result["skipped_rows"],
        status=result["status"],
    )


@router.post("/correlations/link")
def link_correlations(db: Session = Depends(get_db)) -> dict[str, int]:
    service = CorrelationLinkerService(db)
    return service.link_events_to_incidents()
