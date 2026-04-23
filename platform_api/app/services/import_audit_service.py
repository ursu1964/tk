from __future__ import annotations

from app.models.audit_log import AuditLog
from app.repositories.audit_log_repository import AuditLogRepository


class ImportAuditService:
    def __init__(self, repo: AuditLogRepository) -> None:
        self.repo = repo

    def log_result(
        self,
        *,
        action: str,
        entity_type: str,
        status: str,
        source: str | None,
        details: str | None,
        parsed_rows: int,
        imported_rows: int,
        skipped_rows: int,
    ) -> AuditLog:
        audit = AuditLog(
            action=action,
            entity_type=entity_type,
            status=status,
            source=source,
            details=details,
            parsed_rows=parsed_rows,
            imported_rows=imported_rows,
            skipped_rows=skipped_rows,
        )
        return self.repo.create(audit)
