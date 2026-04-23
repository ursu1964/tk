from __future__ import annotations

from collections import Counter
from statistics import mean

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models.action_outcome import ActionOutcome
from app.models.predictive_run import PredictiveRun


def _is_success(outcome: dict) -> bool:
    if "success" in outcome:
        return bool(outcome.get("success"))
    status = str(outcome.get("status") or "").lower()
    return status in {"executed", "completed", "success", "rolled_back", "approved"}


class FeedbackService:
    def __init__(self, db: Session, tenant_id: str | None = None) -> None:
        self.db = db
        self.tenant_id = tenant_id

    def build_summary(self) -> dict:
        return {
            "action_feedback": self._action_feedback(),
            "forecast_feedback": self._forecast_feedback(),
            "learning_note": (
                "Action outcomes teach the system which responses actually succeed, while predictive runs show how much the forecast "
                "moves away from the baseline and simulation pattern."
            ),
        }

    def _action_feedback(self) -> dict:
        rows = self.db.execute(select(ActionOutcome).order_by(desc(ActionOutcome.created_at))).scalars().all()
        if not rows:
            return {
                "action_count": 0,
                "success_rate": 0.0,
                "recent_success_rate": 0.0,
                "top_action": None,
                "top_action_success_rate": 0.0,
                "top_action_count": 0,
                "source": "action_outcomes",
            }

        action_counts: Counter[str] = Counter()
        action_successes: Counter[str] = Counter()
        recent_window = rows[:10]
        recent_successes = 0

        for row in rows:
            outcome = row.outcome or {}
            success = _is_success(outcome)
            action = str(row.action or "unknown")
            action_counts[action] += 1
            if success:
                action_successes[action] += 1

        for row in recent_window:
            if _is_success(row.outcome or {}):
                recent_successes += 1

        top_action = None
        top_action_count = 0
        top_action_success_rate = 0.0
        if action_counts:
            top_action = action_counts.most_common(1)[0][0]
            top_action_count = action_counts[top_action]
            top_action_success_rate = round(action_successes[top_action] / top_action_count if top_action_count else 0.0, 4)

        total_successes = sum(action_successes.values())
        success_rate = round(total_successes / len(rows), 4)
        recent_success_rate = round(recent_successes / len(recent_window), 4) if recent_window else 0.0

        return {
            "action_count": len(rows),
            "success_rate": success_rate,
            "recent_success_rate": recent_success_rate,
            "top_action": top_action,
            "top_action_success_rate": top_action_success_rate,
            "top_action_count": top_action_count,
            "source": "action_outcomes",
        }

    def _forecast_feedback(self) -> dict:
        query = self.db.query(PredictiveRun).filter(PredictiveRun.status == "completed")
        if self.tenant_id is not None and hasattr(PredictiveRun, "tenant_id"):
            query = query.filter(PredictiveRun.tenant_id == self.tenant_id)
        rows = query.order_by(PredictiveRun.created_at.desc()).limit(25).all()
        if not rows:
            return {
                "run_count": 0,
                "consistency_score": 0.0,
                "avg_peak_drift": 0.0,
                "avg_mean_drift": 0.0,
                "avg_confidence_drift": 0.0,
                "trend_agreement_rate": 0.0,
                "source": "predictive_runs",
            }

        peak_drifts: list[float] = []
        mean_drifts: list[float] = []
        confidence_drifts: list[float] = []
        trend_agreements = 0

        for row in rows:
            comparison = row.comparison or {}
            forecast = row.forecast or {}
            baseline = row.baseline_forecast or {}
            peak_delta = float(comparison.get("peak_delta", 0.0) or 0.0)
            mean_delta = float(comparison.get("mean_delta", 0.0) or 0.0)
            confidence_delta = float(comparison.get("confidence_delta", 0.0) or 0.0)
            peak_drifts.append(abs(peak_delta))
            mean_drifts.append(abs(mean_delta))
            confidence_drifts.append(abs(confidence_delta))

            scenario_trend = str(comparison.get("scenario_trend") or forecast.get("trend") or "").lower()
            baseline_trend = str(comparison.get("baseline_trend") or baseline.get("trend") or "").lower()
            if scenario_trend and scenario_trend == baseline_trend:
                trend_agreements += 1

        avg_peak_drift = round(mean(peak_drifts), 4)
        avg_mean_drift = round(mean(mean_drifts), 4)
        avg_confidence_drift = round(mean(confidence_drifts), 4)
        consistency_penalty = min(1.0, (avg_peak_drift / 100.0) + (avg_mean_drift / 100.0) + avg_confidence_drift)
        consistency_score = round(max(0.0, 1.0 - consistency_penalty / 3.0), 4)

        return {
            "run_count": len(rows),
            "consistency_score": consistency_score,
            "avg_peak_drift": avg_peak_drift,
            "avg_mean_drift": avg_mean_drift,
            "avg_confidence_drift": avg_confidence_drift,
            "trend_agreement_rate": round(trend_agreements / len(rows), 4),
            "source": "predictive_runs",
        }
