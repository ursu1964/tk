from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import settings
from app.ingestion.mappers.incident_mapper import map_incident_record_to_model
from app.ingestion.normalizers.incident_normalizer import normalize_incident_record
from app.ingestion.parsers.incident_csv_parser import parse_incident_csv
from app.ingestion.validators.incident_validator import validate_incident_record
from app.models.incident import Incident
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.incident_repository import IncidentRepository
from app.services.import_audit_service import ImportAuditService


class IncidentIngestionService:
    def __init__(self, db: Session, tenant_id: str | None = None) -> None:
        self.db = db
        self.tenant_id = tenant_id or settings.DEFAULT_TENANT_ID
        self.incident_repo = IncidentRepository(db)
        self.audit_service = ImportAuditService(AuditLogRepository(db))

    def import_from_csv(self, file_path: str) -> dict:
        raw_rows = parse_incident_csv(file_path)

        parsed_rows = len(raw_rows)
        imported_rows = 0
        skipped_rows = 0
        validation_errors: list[str] = []

        try:
            for row_number, raw_record in enumerate(raw_rows, start=2):
                errors = validate_incident_record(raw_record, row_number=row_number)
                if errors:
                    skipped_rows += 1
                    validation_errors.extend(errors)
                    continue

                normalized = normalize_incident_record(raw_record)

                existing = self.incident_repo.get_by_number(normalized["number"], tenant_id=self.tenant_id)
                if existing is not None:
                    skipped_rows += 1
                    validation_errors.append(
                        f"row {row_number}: incident number already exists '{normalized['number']}'"
                    )
                    continue

                incident: Incident = map_incident_record_to_model(normalized)
                incident.tenant_id = self.tenant_id
                self.db.add(incident)
                imported_rows += 1

            self.audit_service.log_result(
                action="IMPORT",
                entity_type="incident",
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
