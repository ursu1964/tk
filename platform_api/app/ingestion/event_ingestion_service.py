from __future__ import annotations

from sqlalchemy.orm import Session

from app.ingestion.mappers.event_mapper import map_event_record_to_model
from app.ingestion.normalizers.event_normalizer import normalize_event_record
from app.ingestion.parsers.event_csv_parser import parse_event_csv
from app.ingestion.validators.event_validator import validate_event_record
from app.models.event import Event
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.event_repository import EventRepository
from app.services.import_audit_service import ImportAuditService


class EventIngestionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.event_repo = EventRepository(db)
        self.audit_service = ImportAuditService(AuditLogRepository(db))

    def import_from_csv(self, file_path: str) -> dict:
        raw_rows = parse_event_csv(file_path)

        parsed_rows = len(raw_rows)
        imported_rows = 0
        skipped_rows = 0
        validation_errors: list[str] = []

        try:
            for row_number, raw_record in enumerate(raw_rows, start=2):
                errors = validate_event_record(raw_record, row_number=row_number)
                if errors:
                    skipped_rows += 1
                    validation_errors.extend(errors)
                    continue

                normalized = normalize_event_record(raw_record)

                existing = self.event_repo.get_existing_duplicate(
                    event_time=normalized.get("event_time"),
                    source=normalized.get("source"),
                    correlation_id=normalized.get("correlation_id"),
                    message=normalized.get("message"),
                )
                if existing is not None:
                    skipped_rows += 1
                    validation_errors.append(f"row {row_number}: duplicate event detected")
                    continue

                event: Event = map_event_record_to_model(normalized)
                self.db.add(event)
                imported_rows += 1

            self.audit_service.log_result(
                action="IMPORT",
                entity_type="event",
                status="completed",
                source=file_path,
                details="; ".join(validation_errors[:20]) if validation_errors else None,
                parsed_rows=parsed_rows,
                imported_rows=imported_rows,
                skipped_rows=skipped_rows,
            )
            self.db.commit()
            return {
                "file_path": file_path,
                "parsed_rows": parsed_rows,
                "imported_rows": imported_rows,
                "skipped_rows": skipped_rows,
                "status": "completed",
                "errors": validation_errors,
            }
        except Exception:
            self.db.rollback()
            raise
