from __future__ import annotations


class BaseAgent:
    name: str = "base"

    def process(self, event: dict) -> dict:
        raise NotImplementedError
