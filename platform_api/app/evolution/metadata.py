from __future__ import annotations

import random


def choose_strategy(strategies: list[dict], exploration_rate: float = 0.1) -> dict:
    if not strategies:
        return {}
    if random.random() < exploration_rate:
        return random.choice(strategies)
    return sorted(strategies, key=lambda item: item.get("score", 0.0), reverse=True)[0]
