from __future__ import annotations


def load_scenario(scenario: dict | None, *, fallback_state: dict) -> dict:
    if scenario and isinstance(scenario, dict):
        return scenario
    return fallback_state

