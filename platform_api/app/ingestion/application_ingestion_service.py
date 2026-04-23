from __future__ import annotations

from sqlalchemy.orm import Session

from app.ingestion.mappers.application_mapper import map_application_record_to_model
from app.ingestion.normalizers.application_normalizer import normalize_application_record
from app.ingestion.parsers.application_csv_parser import parse_application_csv
from app.ingestion.validators.application_validator import validate_application_record
from app.models.application import Application
from app.repositories.application_repository import ApplicationRepository
from app.repositories.audit_log_repository import AuditLogRepository
from app.services.import_audit_service import ImportAuditService


class ApplicationIngestionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ApplicationRepository(db)
        self.audit_service = ImportAuditService(AuditLogRepository(db))

    def import_from_csv(self, file_path: str) -> dict:
        raw_rows = parse_application_csv(file_path)

        parsed_rows = len(raw_rows)
        imported_rows = 0
        skipped_rows = 0
        validation_errors: list[str] = []

        try:
            for row_number, raw_record in enumerate(raw_rows, start=2):
                errors = validate_application_record(raw_record, row_number)
                if errors:
                    skipped_rows += 1
                    validation_errors.extend(errors)
                    continue

                normalized = normalize_application_record(raw_record)

                existing = self.repo.get_by_name(normalized["name"])
                if existing is not None:
                    skipped_rows += 1
                    validation_errors.append(
                        f"row {row_number}: application already exists '{normalized['name']}'"
                    )
                    continue

                application: Application = map_application_record_to_model(normalized)
                self.db.add(application)
                imported_rows += 1

            self.audit_service.log_result(
                action="IMPORT",
                entity_type="application",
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
            }
        except Exception:
            self.db.rollback()
            raise
