from __future__ import annotations


def can_override(*, role: str) -> bool:
    return role == "admin"


def build_override_record(
    *,
    snapshot_id: str,
    requested_action: str,
    actor: str | None,
    policy_code: str | None,
    reason: str,
    approved: bool = False,
) -> dict:
    return {
        "snapshot_id": snapshot_id,
        "requested_action": requested_action,
        "actor": actor,
        "policy_code": policy_code,
        "reason": reason,
        "approved": approved,
    }
