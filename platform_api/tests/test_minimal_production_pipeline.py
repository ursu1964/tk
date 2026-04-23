from __future__ import annotations

from app.services.module_registry_service import ModuleRegistryService


def test_production_core_catalog_is_minimal():
    service = ModuleRegistryService()
    catalog = service.catalog(scope="core")

    assert catalog["scope"] == "core"
    assert catalog["production_pipeline"] == [
        "correlation_graph",
        "entropy_shannon",
        "stability_classifier",
        "advisory_rules_engine",
    ]
    assert set(catalog["modules"]) == {
        "correlation_graph",
        "entropy_shannon",
        "stability_classifier",
        "advisory_rules_engine",
    }


def test_production_core_pipeline_returns_advisory():
    service = ModuleRegistryService()
    result = service.run_production_core(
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
    assert result["output"]["advisory"]["action"] in {"monitor", "monitor_hotspots", "investigate_root_cause"}
