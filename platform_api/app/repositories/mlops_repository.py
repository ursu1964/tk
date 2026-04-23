from __future__ import annotations

from types import SimpleNamespace

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.orm import configure_mappers

from app.models.application import Application  # noqa: F401
from app.models.event import Event  # noqa: F401
from app.models.incident import Incident  # noqa: F401
from app.models.server import Server  # noqa: F401
from app.models.event_incident_link import EventIncidentLink  # noqa: F401
from app.models.event_server_link import EventServerLink  # noqa: F401
from app.models.incident_application_link import IncidentApplicationLink  # noqa: F401
from app.models.incident_server_link import IncidentServerLink  # noqa: F401
from app.models.server_application_link import ServerApplicationLink  # noqa: F401
from app.models.ml_dataset_registry import MlDatasetRegistry
from app.models.ml_experiment import MlExperiment
from app.models.ml_feature_registry import MlFeatureRegistry
from app.models.ml_model_approval_request import MlModelApprovalRequest
from app.models.ml_model_registry import MlModelRegistry
from app.models.ml_model_rollback_event import MlModelRollbackEvent

# Ensure the full relationship graph is registered before any MLOps query
# touches the ORM. This avoids lazy mapper configuration failing in backtest
# and experiment comparison flows.
configure_mappers()


class MlopsRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_models(self) -> list[MlModelRegistry]:
        rows = self.db.execute(select(MlModelRegistry.__table__).order_by(MlModelRegistry.__table__.c.created_at.desc())).mappings().all()
        return [SimpleNamespace(**dict(row)) for row in rows]

    def get_model(self, model_id) -> MlModelRegistry | None:
        row = (
            self.db.execute(
                select(MlModelRegistry.__table__).where(MlModelRegistry.__table__.c.id == model_id).limit(1)
            )
            .mappings()
            .first()
        )
        return SimpleNamespace(**dict(row)) if row else None

    def list_experiments(self) -> list[MlExperiment]:
        rows = self.db.execute(select(MlExperiment.__table__).order_by(MlExperiment.__table__.c.created_at.desc())).mappings().all()
        return [SimpleNamespace(**dict(row)) for row in rows]

    def list_features(self) -> list[MlFeatureRegistry]:
        rows = self.db.execute(select(MlFeatureRegistry.__table__).order_by(MlFeatureRegistry.__table__.c.created_at.desc())).mappings().all()
        return [SimpleNamespace(**dict(row)) for row in rows]

    def list_datasets(self) -> list[MlDatasetRegistry]:
        rows = self.db.execute(select(MlDatasetRegistry.__table__).order_by(MlDatasetRegistry.__table__.c.created_at.desc())).mappings().all()
        return [SimpleNamespace(**dict(row)) for row in rows]

    def create_approval(self, row: MlModelApprovalRequest) -> MlModelApprovalRequest:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_pending_approvals(self) -> list[MlModelApprovalRequest]:
        return (
            self.db.query(MlModelApprovalRequest)
            .filter(MlModelApprovalRequest.status == "pending")
            .order_by(MlModelApprovalRequest.created_at.desc())
            .all()
        )

    def get_approval(self, approval_id) -> MlModelApprovalRequest | None:
        return self.db.query(MlModelApprovalRequest).filter(MlModelApprovalRequest.id == approval_id).first()

    def create_rollback(self, row: MlModelRollbackEvent) -> MlModelRollbackEvent:
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_rollbacks(self) -> list[MlModelRollbackEvent]:
        return self.db.query(MlModelRollbackEvent).order_by(MlModelRollbackEvent.created_at.desc()).all()
