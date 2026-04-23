from __future__ import annotations


def build_partition(environment: str, service: str, priority: int) -> str:
    return f"{environment}:{service}:P{priority}"
