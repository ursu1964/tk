from __future__ import annotations

from datetime import timedelta

try:  # pragma: no cover - optional dependency scaffold
    from temporalio import workflow
except ImportError:  # pragma: no cover - optional dependency scaffold
    workflow = None  # type: ignore[assignment]

from app.temporal.activities.analytics import get_metrics, run_analytics
from app.temporal.activities.commands import interpret_command
from app.temporal.activities.notifications import format_response, send_notification
from app.temporal.activities.simulation import run_simulation
from app.temporal.client import TemporalUnavailableError


if workflow is None:  # pragma: no cover - optional dependency scaffold
    class VoiceCommandWorkflow:  # type: ignore[no-redef]
        async def run(self, payload: dict) -> dict:
            raise TemporalUnavailableError("Temporal SDK is not installed")
else:
    @workflow.defn
    class VoiceCommandWorkflow:
        @workflow.run
        async def run(self, payload: dict) -> dict:
            interpreted = await workflow.execute_activity(
                interpret_command,
                payload,
                start_to_close_timeout=timedelta(seconds=5),
            )

            intent = interpreted.get("intent", "unknown")
            if intent == "check_chaos":
                result = await workflow.execute_activity(
                    get_metrics,
                    payload,
                    start_to_close_timeout=timedelta(seconds=10),
                )
            elif intent == "run_analytics":
                result = await workflow.execute_activity(
                    run_analytics,
                    payload,
                    start_to_close_timeout=timedelta(seconds=20),
                )
            elif intent == "simulate_outage":
                result = await workflow.execute_activity(
                    run_simulation,
                    {
                        "scenario_code": payload.get("scenario_code", "degradation"),
                        "steps": payload.get("steps", 20),
                        "chaos_intensity": payload.get("chaos_intensity", 0.5),
                    },
                    start_to_close_timeout=timedelta(seconds=30),
                )
            else:
                result = {"message": "Unknown command", "payload": payload}

            formatted = await workflow.execute_activity(
                format_response,
                result,
                start_to_close_timeout=timedelta(seconds=5),
            )

            await workflow.execute_activity(
                send_notification,
                formatted,
                start_to_close_timeout=timedelta(seconds=5),
            )

            return {
                "interpreted": interpreted,
                "result": result,
                "formatted": formatted,
            }
