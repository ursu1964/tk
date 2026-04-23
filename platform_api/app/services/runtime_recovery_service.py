from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.domain.reporting.dead_letter_policy import build_dead_letter_record, should_dead_letter
from app.domain.reporting.recovery_actions import apply_recovery_action
from app.models.admin_recovery_action import AdminRecoveryAction
from app.models.dead_letter_record import DeadLetterRecord
from app.repositories.report_outbound_repository import ReportOutboundRepository
from app.repositories.runtime_repository import RuntimeRepository


class RuntimeRecoveryService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.runtime_repo = RuntimeRepository(db)
        self.outbound_repo = ReportOutboundRepository(db)

    def check_and_dead_letter(self, job) -> None:
        if not should_dead_letter(state=job.state):
            return

        existing = self.runtime_repo.list_dead_letters(limit=200)
        if any(str(item.outbound_job_id) == str(job.id) for item in existing):
            return

        record = build_dead_letter_record(job=job, reason_code="MAX_RETRIES_EXCEEDED")
        self.runtime_repo.create_dead_letter(DeadLetterRecord(**record))
        job.state = "dead_lettered"
        self.outbound_repo.save_job(job)

    def list_dead_letters(self) -> list[dict]:
        rows = self.runtime_repo.list_dead_letters()
        return [
            {
                "id": str(item.id),
                "outbound_job_id": str(item.outbound_job_id),
                "snapshot_id": str(item.snapshot_id),
                "channel_code": item.channel_code,
                "group_code": item.group_code,
                "reason_code": item.reason_code,
                "error_message": item.error_message,
                "created_at": item.created_at.isoformat(),
            }
            for item in rows
        ]

    def apply_action(
        self,
        *,
        outbound_job_id: uuid.UUID,
        action_type: str,
        actor: str | None,
        note: str | None,
    ) -> dict | None:
        job = self.outbound_repo.get_job(outbound_job_id)
        if job is None:
            return None

        job.state = apply_recovery_action(current_state=job.state, action_type=action_type)
        if action_type == "reset_retry":
            job.retry_count = 0
            job.next_retry_at = None
            job.last_error = None

        self.outbound_repo.save_job(job)

        action = self.runtime_repo.create_recovery_action(
            AdminRecoveryAction(
                outbound_job_id=job.id,
                action_type=action_type,
                actor=actor,
                note=note,
                details={"new_state": job.state},
            )
        )

        return {
            "job_id": str(job.id),
            "state": job.state,
            "recovery_action_id": str(action.id),
        }
