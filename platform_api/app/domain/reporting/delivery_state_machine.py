from __future__ import annotations


VALID_STATES = {"queued", "sent", "delivered", "failed", "cancelled"}


def next_delivery_state(*, current_state: str, outcome: str) -> str:
    if outcome == "send":
        return "sent"
    if outcome == "deliver":
        return "delivered"
    if outcome == "fail":
        return "failed"
    if outcome == "cancel":
        return "cancelled"
    return current_state
