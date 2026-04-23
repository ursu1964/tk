from __future__ import annotations


VALID_ACTIONS = {"replay", "cancel", "quarantine", "reset_retry"}


def apply_recovery_action(*, current_state: str, action_type: str) -> str:
    if action_type == "cancel":
        return "cancelled"
    if action_type == "quarantine":
        return "dead_lettered"
    if action_type in {"replay", "reset_retry"}:
        return "queued"
    return current_state
