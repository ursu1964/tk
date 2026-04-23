from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.marl_policy_version import MarlPolicyVersion


class MarlPolicyRegistry:
    def __init__(self, db: Session) -> None:
        self.db = db

    def latest_candidate(self, policy_name: str) -> MarlPolicyVersion | None:
        return (
            self.db.query(MarlPolicyVersion)
            .filter(MarlPolicyVersion.policy_name == policy_name)
            .order_by(MarlPolicyVersion.created_at.desc())
            .first()
        )

