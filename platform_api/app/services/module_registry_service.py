from __future__ import annotations

from typing import Any

from app.modules.pipeline import PipelineEngine
from app.modules.registry import ModuleRegistry


class ModuleRegistryService:
    def __init__(self, module_path: str | None = None) -> None:
        self.registry = ModuleRegistry(module_path)
        self.registry.load_modules()
        self.pipeline = PipelineEngine(self.registry)

    def catalog(self, scope: str = "full") -> dict[str, Any]:
        descriptors = self.registry.describe()
        if scope == "core":
            allowed = {
                "correlation_graph",
                "entropy_shannon",
                "stability_classifier",
                "advisory_rules_engine",
            }
            descriptors = [item for item in descriptors if item["name"] in allowed]
        return {
            "scope": scope,
            "modules": [item["name"] for item in descriptors],
            "descriptors": descriptors,
            "production_pipeline": [
                "correlation_graph",
                "entropy_shannon",
                "stability_classifier",
                "advisory_rules_engine",
            ],
        }

    def run_pipeline(
        self,
        *,
        pipeline: list[str],
        input_data: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return self.pipeline.run(pipeline=pipeline, input_data=input_data, context=context or {})

    def run_production_core(
        self,
        *,
        input_data: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return self.pipeline.run_production_core(input_data=input_data, context=context or {})
