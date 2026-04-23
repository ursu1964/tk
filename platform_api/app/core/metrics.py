from __future__ import annotations

try:
    from prometheus_client import Counter, Histogram
except ImportError:  # pragma: no cover - optional runtime dependency
    Counter = None
    Histogram = None


jobs = Counter("jobs_total", "Total jobs processed") if Counter is not None else None
pipeline_runs = Counter("pipeline_runs_total", "Total pipeline executions") if Counter is not None else None
decision_actions_total = Counter("decision_actions_total", "Actions chosen", ["action"]) if Counter is not None else None
pipeline_latency = Histogram("pipeline_latency_seconds", "Pipeline execution latency") if Histogram is not None else None


def record() -> None:
    if jobs is not None:
        jobs.inc()


def record_pipeline_run() -> None:
    if pipeline_runs is not None:
        pipeline_runs.inc()


def record_decision(action: str) -> None:
    if decision_actions_total is not None:
        decision_actions_total.labels(action=action).inc()

def make_metric_snapshot(*, queued: int, delivered: int, failed: int, retryable: int, terminal: int, average_duration_ms: float) -> dict:
    return {
        "queued_jobs": queued,
        "delivered_jobs": delivered,
        "failed_jobs": failed,
        "retryable_jobs": retryable,
        "terminal_failures": terminal,
        "average_duration_ms": round(average_duration_ms, 2),
    }
