from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.ml_dataset_registry import MlDatasetRegistry
from app.models.ml_experiment import MlExperiment
from app.models.ml_feature_registry import MlFeatureRegistry
from app.models.ml_model_approval_request import MlModelApprovalRequest
from app.models.ml_model_registry import MlModelRegistry
from app.models.ml_model_rollback_event import MlModelRollbackEvent


class MlopsRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_models(self) -> list[MlModelRegistry]:
        return self.db.query(MlModelRegistry).order_by(MlModelRegistry.created_at.desc()).all()

    def get_model(self, model_id) -> MlModelRegistry | None:
        return self.db.query(MlModelRegistry).filter(MlModelRegistry.id == model_id).first()

    def list_experiments(self) -> list[MlExperiment]:
        return self.db.query(MlExperiment).order_by(MlExperiment.created_at.desc()).all()

    def list_features(self) -> list[MlFeatureRegistry]:
        return self.db.query(MlFeatureRegistry).order_by(MlFeatureRegistry.created_at.desc()).all()

    def list_datasets(self) -> list[MlDatasetRegistry]:
        return self.db.query(MlDatasetRegistry).order_by(MlDatasetRegistry.created_at.desc()).all()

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
