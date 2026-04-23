from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Protocol
from uuid import UUID, uuid4


class BaseModule(Protocol):
    name: str
    version: str

    def execute(self, data: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError


@dataclass(frozen=True)
class ModuleManifest:
    name: str
    version: str
    type: str
    description: str
    entrypoint: str
    input_schema: str
    output_schema: str
    deterministic: bool = True
    side_effects: bool = False
    author: str = "system"
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).date().isoformat())


@dataclass(frozen=True)
class ModuleContext:
    analysis_id: str | None = None
    job_id: str | None = None
    scenario_id: str | None = None
    workspace_id: str | None = None
    environment: str = "local"
    pipeline_id: str | None = None
    execution_id: str = field(default_factory=lambda: str(uuid4()))
    version: str = "v1"


@dataclass(frozen=True)
class ModuleExecutionRecord:
    execution_id: str
    analysis_id: str | None
    pipeline: list[str]
    module_versions: dict[str, str]
    input_hash: str
    output_hash: str
    status: str
    timestamp: str
    metadata: dict[str, Any] = field(default_factory=dict)


ModuleResult = dict[str, Any]
