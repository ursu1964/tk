from __future__ import annotations


def gate(action: str, risk: str, approved: bool = False) -> bool:
    if risk == "high":
        return approved
    return True
