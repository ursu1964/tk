from __future__ import annotations


class PipelineAdapter:
    def __init__(self, pipeline_engine) -> None:
        self.pipeline_engine = pipeline_engine

    def run(self, state):
        input_data = {
            "events": state.incidents,
            "time_series": [float(item.get("severity", 0.0)) for item in state.incidents],
            "entropy": state.entropy,
        }
        return self.pipeline_engine.run(
            pipeline=[
                "correlation_graph",
                "entropy_shannon",
                "stability_classifier",
                "advisory_rules_engine",
            ],
            input_data=input_data,
            context={},
        )
