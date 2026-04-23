from __future__ import annotations


class ServiceGraph:
    def __init__(self) -> None:
        self.nodes: dict[str, dict] = {}
        self.edges: dict[str, list[str]] = {}

    def add_service(self, name: str, metrics: dict | None = None) -> None:
        self.nodes[name] = dict(metrics or {})

    def add_dependency(self, src: str, dst: str) -> None:
        self.edges.setdefault(src, []).append(dst)

    def parents_of(self, node: str) -> list[str]:
        parents: list[str] = []
        for src, destinations in self.edges.items():
            if node in destinations:
                parents.append(src)
        return parents

