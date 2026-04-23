from __future__ import annotations


def advance_tick(state: dict, step: int) -> dict:
    state["tick"] = step
    return state
