from __future__ import annotations


class ReplayBuffer:
    def __init__(self) -> None:
        self._items: list[dict] = []

    def add(self, item: dict) -> None:
        self._items.append(item)

    def sample(self, limit: int = 50) -> list[dict]:
        return self._items[-limit:]

