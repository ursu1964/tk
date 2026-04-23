from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.mlops.evaluation.backtest_engine import backtest
from app.mlops.evaluation.evaluation_report import build_evaluation_report
from app.mlops.evaluation.metrics import evaluate_backtest
from app.mlops.governance.drift_policy import detect_drift
from app.mlops.governance.policies import safe_inference
from app.mlops.governance.policies import model_policy
from app.mlops.lineage.model_lineage import get_model_lineage
from app.mlops.promotion.approval_workflow import build_approval_payload
from app.mlops.promotion.promotion_engine import passes_thresholds, promote_model
from app.mlops.promotion.rollback_engine import rollback_model
from app.mlops.training.training_runner import train_model, DeterministicForecastModel
from app.models.ml_model_approval_request import MlModelApprovalRequest
from app.models.ml_model_registry import MlModelRegistry
from app.models.ml_model_rollback_event import MlModelRollbackEvent
from app.repositories.analytics_repository import AnalyticsRepository
from app.repositories.mlops_repository import MlopsRepository


class MlopsService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = MlopsRepository(db)
        self.analytics_repo = AnalyticsRepository(db)

    def _series(self) -> list[float]:
        rows = self.analytics_repo.incidents_over_time(bucket="day", limit=30)
        return [float(row.incident_count or 0) for row in rows]

    def train(self) -> dict:
        series = self._series()
        return train_model(
            self.db,
            model_name="pressure_forecast",
            series=series,
            feature_definition="daily incident pressure over time",
            environment=settings.APP_ENV,
        )

    def list_experiments(self) -> list[dict]:
        return [
            {
                "id": str(item.id),
                "model_name": item.model_name,
                "parameters": item.parameters,
                "dataset_version": item.dataset_version,
                "feature_version": item.feature_version,
                "metrics": item.metrics,
                "created_at": item.created_at.isoformat(),
            }
            for item in self.repo.list_experiments()
        ]

    def backtest_model(self, model_id: uuid.UUID) -> dict | None:
        model = self.repo.get_model(model_id)
        if model is None:
            return None

        series = self._series()
        predictor = DeterministicForecastModel(
            model_name=model.model_name,
            version=model.version,
            dataset_version=model.dataset_version or "",
            feature_version=model.feature_version or "",
            slope=float(model.metrics.get("slope", 0.0)) if isinstance(model.metrics, dict) else 0.0,
            bias=float(model.metrics.get("bias", 0.0)) if isinstance(model.metrics, dict) else 0.0,
        )
        results = backtest(predictor, series, window=min(12, max(3, len(series) // 2)))
        metrics = evaluate_backtest(results, threshold=max(series) * 0.75 if series else 0.0)
        return {
            "model": {
                "id": str(model.id),
                "model_name": model.model_name,
                "version": model.version,
                "status": model.status,
                "environment": model.environment,
                "dataset_version": model.dataset_version,
                "feature_version": model.feature_version,
                "metrics": model.metrics,
                "drift_score": model.drift_score,
            },
            "results": results,
            "metrics": metrics,
            "report": build_evaluation_report(
                model_name=model.model_name,
                model_version=model.version,
                metrics=metrics,
                backtest_results=results,
            ),
        }

    def promote(self, model_id: uuid.UUID) -> dict | None:
        model = self.repo.get_model(model_id)
        if model is None:
            return None

        policy = model_policy(model)
        if not passes_thresholds(model.metrics):
            model.status = "deprecated"
            self.db.add(model)
            self.db.commit()
            self.db.refresh(model)
            return {"status": "REJECTED", "model_id": str(model.id)}

        if policy.get("require_approval", False):
            approval = self.repo.create_approval(
                MlModelApprovalRequest(
                    model_id=model.id,
                    model_name=model.model_name,
                    version=model.version,
                    environment=model.environment,
                    reason="Production model promotion requires approval.",
                    context={"policy": policy, "metrics": model.metrics},
                )
            )
            model.status = "candidate"
            self.db.add(model)
            self.db.commit()
            self.db.refresh(model)
            return {
                "status": "PENDING",
                "approval": {
                    "id": str(approval.id),
                    "model_id": str(approval.model_id),
                    "status": approval.status,
                    "reason": approval.reason,
                },
                "model": self._model_payload(model),
            }

        model.status = "active"
        model.promoted_at = datetime.now(timezone.utc)
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return {"status": "ACTIVE", "model": self._model_payload(model)}

    def approve_promotion(self, approval_id: uuid.UUID, actor: str | None, note: str | None) -> dict | None:
        approval = self.repo.get_approval(approval_id)
        if approval is None:
            return None

        approval.status = "approved"
        approval.decided_by = actor
        approval.decision_note = note
        approval.decided_at = datetime.now(timezone.utc)
        self.repo.db.add(approval)
        self.repo.db.commit()
        self.repo.db.refresh(approval)

        model = self.repo.get_model(approval.model_id)
        if model is None:
            return None

        model.status = "active"
        model.promoted_at = datetime.now(timezone.utc)
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return {"status": "ACTIVE", "model": self._model_payload(model), "approval_id": str(approval.id)}

    def reject_promotion(self, approval_id: uuid.UUID, actor: str | None, note: str | None) -> dict | None:
        approval = self.repo.get_approval(approval_id)
        if approval is None:
            return None

        approval.status = "rejected"
        approval.decided_by = actor
        approval.decision_note = note
        approval.decided_at = datetime.now(timezone.utc)
        self.repo.db.add(approval)
        self.repo.db.commit()
        self.repo.db.refresh(approval)
        return {"status": "REJECTED", "approval_id": str(approval.id)}

    def rollback(self) -> dict | None:
        active_models = (
            self.db.query(MlModelRegistry)
            .filter(MlModelRegistry.environment == settings.APP_ENV)
            .filter(MlModelRegistry.status == "active")
            .order_by(MlModelRegistry.promoted_at.desc().nullslast(), MlModelRegistry.created_at.desc())
            .all()
        )
        if not active_models:
            return None

        current = active_models[0]
        previous = active_models[1] if len(active_models) > 1 else active_models[0]
        current.status = "deprecated"
        previous.status = "active"
        previous.promoted_at = datetime.now(timezone.utc)
        self.db.add(current)
        self.db.add(previous)
        self.db.commit()

        rollback = self.repo.create_rollback(
            MlModelRollbackEvent(
                from_model_id=current.id,
                to_model_id=previous.id,
                reason="Operational rollback requested from MLOps control plane.",
                details={"from_version": current.version, "to_version": previous.version},
            )
        )

        return {
            "rollback_id": str(rollback.id),
            "from_model_id": str(current.id),
            "to_model_id": str(previous.id),
            "to_model": self._model_payload(previous),
        }

    def get_lineage(self, model_id: uuid.UUID) -> dict | None:
        return get_model_lineage(self.db, model_id)

    def list_models(self) -> list[dict]:
        return [self._model_payload(item) for item in self.repo.list_models()]

    def list_approvals(self) -> list[dict]:
        approvals = self.repo.list_pending_approvals()
        return [
            {
                "id": str(item.id),
                "model_id": str(item.model_id),
                "model_name": item.model_name,
                "version": item.version,
                "environment": item.environment,
                "status": item.status,
                "reason": item.reason,
                "created_at": item.created_at.isoformat(),
                "context": item.context,
            }
            for item in approvals
        ]

    def list_rollbacks(self) -> list[dict]:
        return [
            {
                "id": str(item.id),
                "from_model_id": str(item.from_model_id),
                "to_model_id": str(item.to_model_id),
                "reason": item.reason,
                "details": item.details,
                "created_at": item.created_at.isoformat(),
            }
            for item in self.repo.list_rollbacks()
        ]

    def safe_predict(self, context: dict) -> dict:
        model = (
            self.db.query(MlModelRegistry)
            .filter(MlModelRegistry.environment == settings.APP_ENV)
            .filter(MlModelRegistry.status == "active")
            .order_by(MlModelRegistry.promoted_at.desc().nullslast(), MlModelRegistry.created_at.desc())
            .first()
        )
        if model is None:
            return {"source": "fallback", "prediction": context.get("pressure", 0), "reason": "no active model"}

        policy = model_policy(model)
        if policy.get("degraded"):
            return {"source": "fallback", "prediction": context.get("pressure", 0), "reason": "degraded model", "model_id": str(model.id)}

        drift = detect_drift(
            baseline={"mae": float(model.metrics.get("mae", 0.0) or 0.0)},
            current={"mae": float(model.metrics.get("mae", 0.0) or 0.0)},
        )
        if drift.get("breach"):
            return {"source": "fallback", "prediction": context.get("pressure", 0), "reason": "drift breach", "model_id": str(model.id)}

        prediction = safe_inference(context, model=model)
        prediction["model_id"] = str(model.id)
        return prediction

    def _model_payload(self, model: MlModelRegistry) -> dict:
        return {
            "id": str(model.id),
            "model_name": model.model_name,
            "version": model.version,
            "status": model.status,
            "environment": model.environment,
            "dataset_version": model.dataset_version,
            "feature_version": model.feature_version,
            "experiment_id": str(model.experiment_id) if model.experiment_id else None,
            "metrics": model.metrics,
            "drift_score": model.drift_score,
            "created_at": model.created_at.isoformat(),
            "promoted_at": model.promoted_at.isoformat() if model.promoted_at else None,
            "deprecated_at": model.deprecated_at.isoformat() if model.deprecated_at else None,
        }
