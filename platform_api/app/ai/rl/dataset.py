from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta, timezone
from typing import Any


ACTION_TO_INDEX = {
    "restart_db": 0,
    "restart_service": 0,
    "scale_cluster": 1,
    "scale_k8s": 1,
    "failover": 2,
    "do_nothing": 3,
}

STATE_FEATURE_ORDER = [
    "priority",
    "pressure",
    "chaos_score",
    "entropy",
    "instability",
    "ml_anomaly_score",
    "ml_forecast_peak",
    "decision_confidence",
    "pipeline_latency_seconds",
    "execution_success",
]


def _action_to_index(action: str | dict[str, Any]) -> int:
    action_name = action.get("action") if isinstance(action, dict) else str(action)
    normalized = action_name.lower().strip()
    for key, index in ACTION_TO_INDEX.items():
        if key in normalized:
            return index
    return 3


def _collect_numeric_context(source: dict[str, Any]) -> dict[str, float]:
    state: dict[str, float] = {}
    for key in STATE_FEATURE_ORDER:
        value = source.get(key)
        if isinstance(value, (int, float)):
            state[key] = float(value)
    return state


def _reward_from_record(*, state: dict[str, float], outcome: dict[str, Any], metrics: dict[str, float]) -> float:
    success_value = outcome.get("success")
    if success_value is None and "execution_success" in metrics:
        success_value = bool(metrics.get("execution_success", 0.0) or 0.0)
    success_bonus = 1.0 if success_value else -1.0
    stability_gain = float(outcome.get("stability_gain", metrics.get("stability_gain", 0.0)) or 0.0)
    downtime = float(outcome.get("downtime", metrics.get("downtime", 0.0)) or 0.0)
    cost = float(outcome.get("cost", metrics.get("cost", 0.0)) or 0.0)
    latency = float(metrics.get("latency_p95", 0.0) or 0.0)
    chaos = float(state.get("chaos_score", metrics.get("chaos_score", 0.0)) or 0.0)
    return round(success_bonus + (stability_gain * 2.0) - downtime - cost - (latency * 0.01) - (chaos * 0.5), 4)


def _latest_metrics(metrics_rows: Iterable[dict[str, Any]]) -> dict[str, float]:
    summary: dict[str, float] = {}
    for row in metrics_rows:
        name = str(row.get("metric_name") or "")
        value = float(row.get("value", 0.0) or 0.0)
        if name.endswith("pipeline_latency_seconds"):
            summary["pipeline_latency_seconds"] = value
        elif name.endswith("decision_confidence"):
            summary["decision_confidence"] = value
        elif name.endswith("execution_success"):
            summary["execution_success"] = value
        elif name.endswith("pressure"):
            summary["pressure"] = value
        elif name.endswith("chaos_score"):
            summary["chaos_score"] = value
        elif name.endswith("latency_p95"):
            summary["latency_p95"] = value
        elif name.endswith("error_rate"):
            summary["error_rate"] = value
        elif name.endswith("request_rate"):
            summary["request_rate"] = value
        elif name.endswith("stability_gain"):
            summary["stability_gain"] = value
        elif name.endswith("downtime"):
            summary["downtime"] = value
        elif name.endswith("cost"):
            summary["cost"] = value
    return summary


def build_real_training_dataset(
    *,
    db=None,
    tenant_id: str | None = None,
    limit: int = 200,
    records: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    if records is None and db is None:
        return []

    rows: list[dict[str, Any]] = []
    if records is not None:
        rows = list(records)
    else:
        from app.models.action_outcome import ActionOutcome
        from app.models.metrics_timeseries import MetricsTimeseries

        query = db.query(ActionOutcome)
        if tenant_id is not None and hasattr(ActionOutcome, "tenant_id"):
            query = query.filter(ActionOutcome.context["tenant_id"].as_string() == tenant_id)  # type: ignore[index]
        outcomes = query.order_by(ActionOutcome.created_at.desc()).limit(limit).all()
        for outcome in outcomes:
            window_start = outcome.created_at - timedelta(minutes=10)
            metrics_query = db.query(MetricsTimeseries).filter(MetricsTimeseries.timestamp <= outcome.created_at)
            if tenant_id is not None:
                metrics_query = metrics_query.filter(MetricsTimeseries.tenant_id == tenant_id)
            metrics_rows = (
                metrics_query.order_by(MetricsTimeseries.timestamp.desc()).limit(24).all()
            )
            rows.append(
                {
                    "action": outcome.action,
                    "context": outcome.context or {},
                    "outcome": outcome.outcome or {},
                    "observability": [
                        {
                            "metric_name": metric.metric_name,
                            "value": metric.value,
                            "dimension": metric.dimension,
                            "timestamp": metric.timestamp.isoformat() if metric.timestamp else None,
                        }
                        for metric in metrics_rows
                        if metric.timestamp and metric.timestamp >= window_start
                    ],
                    "created_at": outcome.created_at.isoformat(),
                }
            )

    dataset: list[dict[str, Any]] = []
    for row in rows:
        observability = row.get("observability") or []
        metrics = _latest_metrics(observability)
        context = dict(row.get("context") or {})
        outcome = dict(row.get("outcome") or {})
        state = {
            **_collect_numeric_context(context),
            **_collect_numeric_context(metrics),
        }
        if "pressure" not in state and isinstance(context.get("pressure"), (int, float)):
            state["pressure"] = float(context["pressure"])
        if "chaos_score" not in state and isinstance(context.get("chaos_score"), (int, float)):
            state["chaos_score"] = float(context["chaos_score"])
        reward = _reward_from_record(state=state, outcome=outcome, metrics=metrics)
        state_vector = [round(float(state.get(name, 0.0) or 0.0), 6) for name in STATE_FEATURE_ORDER]
        dataset.append(
            {
                "state": state,
                "state_vector": state_vector,
                "state_features": list(STATE_FEATURE_ORDER),
                "action": str(row.get("action") or outcome.get("action") or "do_nothing"),
                "action_id": _action_to_index(str(row.get("action") or outcome.get("action") or "do_nothing")),
                "reward": reward,
                "context": context,
                "outcome": outcome,
                "observability": observability,
                "observed_at": row.get("created_at") or datetime.now(timezone.utc).isoformat(),
            }
        )
    return dataset
