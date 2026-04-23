from __future__ import annotations

from datetime import timedelta

try:  # pragma: no cover - optional dependency scaffold
    from temporalio import workflow
except ImportError:  # pragma: no cover - optional dependency scaffold
    workflow = None  # type: ignore[assignment]

from app.temporal.activities.actions import execute_action
from app.temporal.activities.autonomy import create_approval_request, record_approval_decision
from app.temporal.activities.notifications import send_notification
from app.temporal.client import TemporalUnavailableError


if workflow is None:  # pragma: no cover - optional dependency scaffold
    class ApprovalWorkflow:  # type: ignore[no-redef]
        async def run(self, payload: dict) -> dict:
            raise TemporalUnavailableError("Temporal SDK is not installed")
else:
    @workflow.defn
    class ApprovalWorkflow:
        def __init__(self) -> None:
            self._decision: dict | None = None

        @workflow.signal
        def approve(self, payload: dict) -> None:
            self._decision = {
                "approved": True,
                "actor": payload.get("actor"),
                "note": payload.get("note"),
            }

        @workflow.signal
        def reject(self, payload: dict) -> None:
            self._decision = {
                "approved": False,
                "actor": payload.get("actor"),
                "note": payload.get("note"),
            }

        @workflow.run
        async def run(self, payload: dict) -> dict:
            approval = await workflow.execute_activity(
                create_approval_request,
                {
                    "workflow_id": workflow.info().workflow_id,
                    "proposal": payload.get("proposal", payload),
                    "context": payload,
                },
                start_to_close_timeout=timedelta(seconds=10),
            )

            await workflow.execute_activity(
                send_notification,
                {
                    "message": f"Approval required for {payload.get('proposal', payload).get('action', 'unknown action')}",
                    "approval_id": approval["approval_id"],
                },
                start_to_close_timeout=timedelta(seconds=10),
            )

            await workflow.wait_condition(lambda: self._decision is not None)
            assert self._decision is not None

            await workflow.execute_activity(
                record_approval_decision,
                {
                    "approval_id": approval["approval_id"],
                    "approved": self._decision["approved"],
                    "actor": self._decision.get("actor"),
                    "note": self._decision.get("note"),
                },
                start_to_close_timeout=timedelta(seconds=10),
            )

            if self._decision["approved"]:
                execution = await workflow.execute_activity(
                    execute_action,
                    payload.get("proposal", payload),
                    start_to_close_timeout=timedelta(seconds=20),
                )
                return {
                    "status": "approved",
                    "approval_id": approval["approval_id"],
                    "execution": execution,
                }

            return {
                "status": "rejected",
                "approval_id": approval["approval_id"],
            }
