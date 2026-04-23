from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Any

try:
    import jsonschema
except ImportError:  # pragma: no cover
    jsonschema = None

from app.modules.base import ModuleContext, ModuleExecutionRecord
from app.modules.registry import ModuleRegistry


class PipelineEngine:
    def __init__(self, registry: ModuleRegistry) -> None:
        self.registry = registry

    def run(self, pipeline: list[str], input_data: dict[str, Any], context: dict[str, Any] | None = None) -> dict[str, Any]:
        merged_context = dict(context or {})
        module_context = ModuleContext(
            analysis_id=merged_context.get("analysis_id"),
            job_id=merged_context.get("job_id"),
            scenario_id=merged_context.get("scenario_id"),
            workspace_id=merged_context.get("workspace_id"),
            environment=merged_context.get("environment", "local"),
            pipeline_id=merged_context.get("pipeline_id"),
            version=merged_context.get("version", "v1"),
        )
        data = dict(input_data)
        module_versions: dict[str, str] = {}
        for step in pipeline:
            plugin = self.registry.get(step)
            registration = self.registry.registry[step]
            manifest = registration.manifest
            self._validate_io(manifest.input_schema, data, module_dir=registration.module_dir)
            result = plugin.execute(data, {**merged_context, "module_context": module_context.__dict__})
            self._validate_io(manifest.output_schema, result, module_dir=registration.module_dir)
            module_versions[step] = manifest.version
            data = result

        record = self.build_record(
            pipeline=pipeline,
            input_data=input_data,
            output_data=data,
            context=module_context,
            module_versions=module_versions,
        )
        return {
            "output": data,
            "execution_record": record.__dict__,
        }

    def run_production_core(self, input_data: dict[str, Any], context: dict[str, Any] | None = None) -> dict:
        return self.run(
            pipeline=[
                "correlation_graph",
                "entropy_shannon",
                "stability_classifier",
                "advisory_rules_engine",
            ],
            input_data=input_data,
            context=context or {},
        )

    def build_record(
        self,
        *,
        pipeline: list[str],
        input_data: dict[str, Any],
        output_data: dict[str, Any],
        context: ModuleContext,
        module_versions: dict[str, str],
    ) -> ModuleExecutionRecord:
        return ModuleExecutionRecord(
            execution_id=context.execution_id,
            analysis_id=context.analysis_id,
            pipeline=list(pipeline),
            module_versions=module_versions,
            input_hash=self._hash_payload(input_data),
            output_hash=self._hash_payload(output_data),
            status="completed",
            timestamp=datetime.now(timezone.utc).isoformat(),
            metadata={
                "environment": context.environment,
                "pipeline_id": context.pipeline_id,
                "scenario_id": context.scenario_id,
                "workspace_id": context.workspace_id,
            },
        )

    def _validate_io(self, schema_path: str, data: dict[str, Any], module_dir) -> None:
        schema = self._load_schema(schema_path, module_dir=module_dir)
        if not schema:
            return
        if jsonschema is None:
            required = schema.get("required", [])
            missing = [field for field in required if field not in data]
            if missing:
                raise ValueError(f"Missing required fields: {missing}")
            return
        jsonschema.validate(instance=data, schema=schema)

    def _load_schema(self, schema_path: str, module_dir) -> dict[str, Any] | None:
        from pathlib import Path
        import json

        schema_file = Path(module_dir) / schema_path
        if not schema_file.exists():
            return None
        return json.loads(schema_file.read_text(encoding="utf-8"))

    def _hash_payload(self, payload: dict[str, Any]) -> str:
        return hashlib.sha256(str(payload).encode("utf-8")).hexdigest()
