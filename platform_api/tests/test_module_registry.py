from __future__ import annotations

from app.modules.registry import ModuleRegistry
from app.modules.pipeline import PipelineEngine


def test_module_registry_loads_core_plugins():
    registry = ModuleRegistry()
    modules = registry.load_modules()

    assert "correlation_graph" in modules
    assert "entropy_shannon" in modules
    assert "chaos_lyapunov" in modules
    assert "stability_classifier" in modules
    assert "chaos_entropy" in modules


def test_pipeline_engine_runs_analysis_chain():
    registry = ModuleRegistry()
    registry.load_modules()
    engine = PipelineEngine(registry)

    result = engine.run(
        pipeline=["correlation_graph", "entropy_shannon", "chaos_lyapunov", "stability_classifier"],
        input_data={
            "events": [
                {"source": "server-1", "target": "server-2", "severity": 1},
                {"source": "server-2", "target": "server-3", "severity": 4},
                {"source": "server-3", "target": "server-4", "severity": 5},
            ]
        },
        context={"analysis_id": "analysis-1"},
    )

    assert result["output"]["stability_state"] in {"stable", "unstable", "critical_chaos"}
    assert result["execution_record"]["pipeline"] == [
        "correlation_graph",
        "entropy_shannon",
        "chaos_lyapunov",
        "stability_classifier",
    ]
