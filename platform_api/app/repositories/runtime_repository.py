from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models.admin_recovery_action import AdminRecoveryAction
from app.models.dead_letter_record import DeadLetterRecord


class RuntimeRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def check_db(self) -> bool:
        try:
            self.db.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    def create_dead_letter(self, row: DeadLetterRecord) -> DeadLetterRecord:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_dead_letters(self, limit: int = 50) -> list[DeadLetterRecord]:
        return (
            self.db.query(DeadLetterRecord)
            .order_by(DeadLetterRecord.created_at.desc())
            .limit(limit)
            .all()
        )

    def create_recovery_action(self, row: AdminRecoveryAction) -> AdminRecoveryAction:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_recovery_actions(self, outbound_job_id) -> list[AdminRecoveryAction]:
        return (
            self.db.query(AdminRecoveryAction)
            .filter(AdminRecoveryAction.outbound_job_id == outbound_job_id)
            .order_by(AdminRecoveryAction.created_at.desc())
            .all()
        )
