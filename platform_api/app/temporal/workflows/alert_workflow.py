from __future__ import annotations

from datetime import timedelta

try:  # pragma: no cover - optional dependency scaffold
    from temporalio import workflow
except ImportError:  # pragma: no cover - optional dependency scaffold
    workflow = None  # type: ignore[assignment]

from app.config import settings
from app.temporal.activities.actions import execute_action
from app.temporal.activities.analytics import get_metrics, run_analytics
from app.temporal.activities.incidents import import_alert
from app.temporal.activities.notifications import send_notification
from app.temporal.activities.autonomy import run_autonomy
from app.temporal.client import TemporalUnavailableError


if workflow is None:  # pragma: no cover - optional dependency scaffold
    class AlertToIncidentWorkflow:  # type: ignore[no-redef]
        async def run(self, alert: dict) -> dict:
            raise TemporalUnavailableError("Temporal SDK is not installed")
else:
    from app.temporal.workflows.approval_workflow import ApprovalWorkflow

    @workflow.defn
    class AlertToIncidentWorkflow:
        @workflow.run
        async def run(self, alert: dict) -> dict:
            incident = await workflow.execute_activity(
                import_alert,
                alert,
                start_to_close_timeout=timedelta(seconds=10),
            )

            analytics = await workflow.execute_activity(
                run_analytics,
                {"alert": alert, "incident": incident},
                start_to_close_timeout=timedelta(seconds=30),
            )

            metrics = await workflow.execute_activity(
                get_metrics,
                {"alert": alert, "incident": incident},
                start_to_close_timeout=timedelta(seconds=10),
            )

            proposal = await workflow.execute_activity(
                run_autonomy,
                {
                    "alert": alert,
                    "incident": incident,
                    "analytics": analytics,
                    "metrics": metrics,
                },
                start_to_close_timeout=timedelta(seconds=20),
            )

            if str(proposal.get("risk", "low")) == "low":
                execution = await workflow.execute_activity(
                    execute_action,
                    proposal,
                    start_to_close_timeout=timedelta(seconds=20),
                )
                await workflow.execute_activity(
                    send_notification,
                    {
                        "message": f"Alert {incident['number']} processed automatically.",
                        "incident": incident,
                        "execution": execution,
                    },
                    start_to_close_timeout=timedelta(seconds=10),
                )
                return {
                    "incident": incident,
                    "analytics": analytics,
                    "metrics": metrics,
                    "proposal": proposal,
                    "execution": execution,
                    "status": "executed",
                }

            approval_id = f"approval-{workflow.info().workflow_id}"
            approval = await workflow.execute_child_workflow(
                ApprovalWorkflow.run,
                {
                    "proposal": proposal,
                    "alert": alert,
                    "metrics": metrics,
                },
                id=approval_id,
                task_queue=settings.TEMPORAL_TASK_QUEUE,
            )

            await workflow.execute_activity(
                send_notification,
                {
                    "message": f"Approval workflow completed for {incident['number']}.",
                    "incident": incident,
                    "approval": approval,
                },
                start_to_close_timeout=timedelta(seconds=10),
            )
            return {
                "incident": incident,
                "analytics": analytics,
                "metrics": metrics,
                "proposal": proposal,
                "approval": approval,
                "status": approval.get("status", "pending"),
            }
