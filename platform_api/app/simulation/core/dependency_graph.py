from __future__ import annotations


class DependencyGraph:
    def __init__(self) -> None:
        self.graph: dict[str, list[str]] = {}

    def add_dependency(self, source: str, target: str) -> None:
        self.graph.setdefault(source, []).append(target)

    def get_impacted(self, node: str) -> list[str]:
        return self.graph.get(node, [])
