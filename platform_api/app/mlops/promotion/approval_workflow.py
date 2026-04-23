from __future__ import annotations


def build_approval_payload(*, model_id: str, reason: str, context: dict) -> dict:
    return {
        "model_id": model_id,
        "reason": reason,
        "context": context,
        "status": "pending",
    }
