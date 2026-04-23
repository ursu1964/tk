from __future__ import annotations

from sqlalchemy.orm import Session

from app.marl.registry.model_registry import MarlModelRegistry


def load_active_policy(db: Session, policy_name: str = "topology_marl_v1") -> dict | None:
    registry = MarlModelRegistry(db)
    policy = registry.latest_active(policy_name)
    if policy is None:
        return None
    return {
        "id": str(policy.id),
        "policy_name": policy.policy_name,
        "version": policy.version,
        "status": policy.status,
        "metrics": policy.metrics,
    }

