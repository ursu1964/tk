from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TwinState:
    servers: dict[str, dict] = field(default_factory=dict)
    applications: dict[str, dict] = field(default_factory=dict)
    incidents: list[dict] = field(default_factory=list)
    metrics: dict[str, float] = field(default_factory=dict)
    dependencies: dict[str, list[str]] = field(default_factory=dict)
    entropy: float = 0.0
    time: int = 0

    def snapshot(self) -> dict[str, float | int]:
        return {
            "entropy": float(self.entropy),
            "incident_count": len(self.incidents),
            "time": self.time,
        }
