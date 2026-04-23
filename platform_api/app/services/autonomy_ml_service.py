from __future__ import annotations

from sqlalchemy.orm import Session

from app.domain.autonomy.adaptive_tuning import build_policy_tuning
from app.domain.autonomy.anomaly_scoring import score_anomaly
from app.domain.autonomy.lstm_forecast import build_lstm_forecast
from app.domain.autonomy.policy_optimizer import optimize_policy
from app.models.autonomy_ml_forecast_snapshot import AutonomyMlForecastSnapshot
from app.models.autonomy_policy_tuning import AutonomyPolicyTuning
from app.models.autonomy_action_event import AutonomyActionEvent
from app.services.mlops_service import MlopsService
from app.repositories.analytics_repository import AnalyticsRepository
from app.repositories.autonomy_ml_repository import AutonomyMlRepository


class AutonomyMlService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.analytics_repo = AnalyticsRepository(db)
        self.repo = AutonomyMlRepository(db)
        self.mlops = MlopsService(db)

    def _pressure_series(self) -> list[float]:
        rows = self.analytics_repo.incidents_over_time(bucket="day", limit=14)
        return [float(row.incident_count or 0) for row in rows]

    def build_insights(self, *, record: bool = False) -> dict:
        pressure_series = self._pressure_series()
        forecast = build_lstm_forecast(series=pressure_series, horizon=6)
        anomaly = score_anomaly(series=pressure_series, forecast=forecast)
        safe_prediction = self.mlops.safe_predict({"pressure": pressure_series[-1] if pressure_series else 0})

        events = (
            self.db.query(AutonomyActionEvent)
            .order_by(AutonomyActionEvent.created_at.desc())
            .limit(100)
            .all()
        )
        event_payload = [
            {
                "action": item.action,
                "risk": item.risk,
                "details": item.details,
                "result_state": item.result_state,
            }
            for item in events
        ]

        actions = ["ESCALATE_ONCALL", "DEEP_ANALYSIS", "CHANGE_FREEZE", "SCALE_ANALYTICS_WORKERS"]
        tunings = [build_policy_tuning(action=action, events=event_payload) for action in actions]

        optimistic_tuning = max(tunings, key=lambda item: item["tuned_score"], default={"tuning_factor": 1.0})
        policy = optimize_policy(
            context={"pressure": pressure_series[-1] if pressure_series else 0},
            tuning=optimistic_tuning,
            forecast=forecast,
            anomaly=anomaly,
        )

        forecast_row = None
        tuning_rows = []
        if record:
            forecast_row = self.repo.create_forecast_snapshot(
                AutonomyMlForecastSnapshot(
                    signal_code="incident_pressure",
                    horizon=forecast["horizon"],
                    input_series=forecast["input_series"],
                    forecast=forecast,
                    anomaly_score=anomaly["score"],
                    confidence=forecast["confidence"],
                    notes="Generated from incident pressure trend series.",
                )
            )

            tuning_rows = [
                self.repo.create_tuning_snapshot(
                    AutonomyPolicyTuning(
                        action=item["action"],
                        base_score=item["base_score"],
                        tuned_score=item["tuned_score"],
                        tuning_factor=item["tuning_factor"],
                        evidence={"success_rate": item["success_rate"], "evidence_count": item["evidence_count"]},
                        note="Adaptive tuning derived from autonomy action history.",
                    )
                )
                for item in tunings
            ]

        summary = [
            f"Forecast trend is {forecast['trend']} with confidence {forecast['confidence']}.",
            f"Anomaly level is {anomaly['level']} at score {anomaly['score']}.",
            f"Active model source: {safe_prediction['source']}.",
            f"Policy tuning recommendation: {', '.join(policy['recommendations'])}.",
        ]

        return {
            "forecast": forecast,
            "anomaly": anomaly,
            "policy": policy,
            "mlops_prediction": safe_prediction,
            "tuning": tunings,
            "summary": summary,
            "forecast_snapshot": (
                {
                    "id": str(forecast_row.id),
                    "signal_code": forecast_row.signal_code,
                    "created_at": forecast_row.created_at.isoformat(),
                }
                if forecast_row is not None
                else {}
            ),
            "tuning_snapshots": [
                {
                    "id": str(row.id),
                    "action": row.action,
                    "tuned_score": row.tuned_score,
                    "created_at": row.created_at.isoformat(),
                }
                for row in tuning_rows
            ],
        }

    def build_forecast(self) -> dict:
        pressure_series = self._pressure_series()
        forecast = build_lstm_forecast(series=pressure_series, horizon=6)
        return forecast

    def list_history(self, limit: int = 10) -> dict:
        forecasts = self.repo.list_forecast_snapshots(limit=limit)
        tunings = self.repo.list_tuning_snapshots(limit=limit)
        return {
            "forecast_snapshots": [
                {
                    "id": str(item.id),
                    "signal_code": item.signal_code,
                    "horizon": item.horizon,
                    "anomaly_score": item.anomaly_score,
                    "confidence": item.confidence,
                    "created_at": item.created_at.isoformat(),
                }
                for item in forecasts
            ],
            "tuning_snapshots": [
                {
                    "id": str(item.id),
                    "action": item.action,
                    "base_score": item.base_score,
                    "tuned_score": item.tuned_score,
                    "tuning_factor": item.tuning_factor,
                    "created_at": item.created_at.isoformat(),
                }
                for item in tunings
            ],
        }
