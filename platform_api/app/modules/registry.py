from __future__ import annotations

import importlib
import json
import inspect
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.modules.base import BaseModule, ModuleManifest


@dataclass(frozen=True)
class RegisteredModule:
    manifest: ModuleManifest
    instance: BaseModule
    module_path: str
    module_dir: Path


class ModuleRegistry:
    def __init__(self, module_path: str | Path | None = None) -> None:
        self.module_path = Path(module_path or Path(__file__).resolve().parent)
        self.registry: dict[str, RegisteredModule] = {}

    def load_modules(self) -> dict[str, RegisteredModule]:
        self.registry.clear()
        for directory in sorted(self.module_path.iterdir()):
            if not directory.is_dir():
                continue
            manifest_path = directory / "manifest.json"
            module_file = directory / "module.py"
            if not manifest_path.exists() or not module_file.exists():
                continue

            manifest = ModuleManifest(**json.loads(manifest_path.read_text(encoding="utf-8")))
            module = importlib.import_module(f"app.modules.{directory.name}.module")
            instance = self._instantiate(module, manifest.name)
            self.registry[manifest.name] = RegisteredModule(
                manifest=manifest,
                instance=instance,
                module_path=f"app.modules.{directory.name}.module",
                module_dir=directory,
            )
        return self.registry

    def get(self, name: str) -> BaseModule:
        if not self.registry:
            self.load_modules()
        return self.registry[name].instance

    def describe(self) -> list[dict[str, Any]]:
        if not self.registry:
            self.load_modules()
        return [
            {
                "name": item.manifest.name,
                "version": item.manifest.version,
                "type": item.manifest.type,
                "description": item.manifest.description,
                "entrypoint": item.manifest.entrypoint,
                "deterministic": item.manifest.deterministic,
                "side_effects": item.manifest.side_effects,
                "module_path": item.module_path,
            }
            for item in self.registry.values()
        ]

    def _instantiate(self, module: Any, manifest_name: str) -> BaseModule:
        for candidate in (
            "ChaosEntropyModule",
            "CorrelationAnalysisModule",
            "Module",
            "Plugin",
        ):
            instance = getattr(module, candidate, None)
            if instance is None:
                continue
            obj = instance() if callable(instance) else instance
            if hasattr(obj, "execute"):
                return obj

        for _, obj in inspect.getmembers(module, inspect.isclass):
            if obj.__module__ != module.__name__:
                continue
            try:
                instance = obj()
            except TypeError:
                continue
            if hasattr(instance, "execute"):
                return instance
        raise ValueError(f"Module '{manifest_name}' does not expose a usable execute() entrypoint")
