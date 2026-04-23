from __future__ import annotations


def shadow_execute(action: str | dict) -> dict:
    return {"status": "simulated", "action": action}
