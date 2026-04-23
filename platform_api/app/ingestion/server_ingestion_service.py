from __future__ import annotations

from sqlalchemy.orm import Session

from app.ingestion.mappers.server_mapper import map_server_record_to_model
from app.ingestion.normalizers.server_normalizer import normalize_server_record
from app.ingestion.parsers.server_csv_parser import parse_server_csv
from app.ingestion.validators.server_validator import validate_server_record
from app.models.server import Server
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.server_repository import ServerRepository
from app.services.import_audit_service import ImportAuditService
from app.services.server_application_linker_service import ServerApplicationLinkerService


class ServerIngestionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ServerRepository(db)
        self.audit_service = ImportAuditService(AuditLogRepository(db))
        self.linker = ServerApplicationLinkerService(db)

    def import_from_csv(self, file_path: str) -> dict:
        raw_rows = parse_server_csv(file_path)

        parsed_rows = len(raw_rows)
        imported_rows = 0
        skipped_rows = 0
        validation_errors: list[str] = []
        normalized_records: list[dict] = []

        try:
            for row_number, raw_record in enumerate(raw_rows, start=2):
                errors = validate_server_record(raw_record, row_number)
                if errors:
                    skipped_rows += 1
                    validation_errors.extend(errors)
                    continue

                normalized = normalize_server_record(raw_record)
                normalized_records.append(normalized)

                existing = self.repo.get_by_hostname(normalized["hostname"])
                if existing is not None:
                    skipped_rows += 1
                    validation_errors.append(
                        f"row {row_number}: server hostname already exists '{normalized['hostname']}'"
                    )
                    continue

                server: Server = map_server_record_to_model(normalized)
                self.db.add(server)
                imported_rows += 1

            self.audit_service.log_result(
                action="IMPORT",
                entity_type="server",
                status="completed",
                source=file_path,
                details="; ".join(validation_errors[:20]) if validation_errors else None,
                parsed_rows=parsed_rows,
                imported_rows=imported_rows,
                skipped_rows=skipped_rows,
            )
            self.db.commit()

            self.linker.link_from_server_records(normalized_records)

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
