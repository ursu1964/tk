from __future__ import annotations


def _score_action(*, action: str, context: dict, forecast: dict) -> float:
    chaos = float(context.get("chaos_score", 0.0) or 0.0)
    instability = float(context.get("instability", 0.0) or 0.0)
    anomaly = float(context.get("ml_anomaly_score", 0.0) or 0.0)
    pressure = float(context.get("pressure", 0.0) or 0.0)
    forecast_peak = float(forecast.get("peak", context.get("ml_forecast_peak", pressure)) or pressure)
    forecast_next = float(
        forecast.get(
            "next_pressure",
            context.get("ml_forecast_next_pressure", forecast_peak),
        )
        or forecast_peak
    )

    if action == "ESCALATE_ONCALL":
        score = (chaos * 0.45) + (instability * 0.25) + (anomaly * 0.2) + (forecast_next / 200.0)
    elif action == "DEEP_ANALYSIS":
        score = (anomaly * 0.55) + (chaos * 0.2) + (forecast_next / 250.0)
    elif action == "CHANGE_FREEZE":
        score = (instability * 0.55) + (anomaly * 0.25) + (forecast_peak / 250.0)
    elif action == "SCALE_ANALYTICS_WORKERS":
        score = min(1.0, (pressure / 100.0) * 0.35 + (forecast_peak / 100.0) * 0.45 + chaos * 0.2)
    else:
        score = max(0.0, min(1.0, chaos * 0.3 + anomaly * 0.3 + instability * 0.3))

    retrieved_memories = context.get("retrieved_memories") or []
    if isinstance(retrieved_memories, list) and retrieved_memories:
        support = 0
        caution = 0
        for memory in retrieved_memories:
            if not isinstance(memory, dict):
                continue
            if str(memory.get("action") or "").lower() != action.lower():
                continue
            if memory.get("success") is True:
                support += 1
            elif memory.get("success") is False:
                caution += 1
        if support > 0:
            score += min(0.12, support * 0.04)
        if caution > 0:
            score -= min(0.08, caution * 0.03)

    return round(max(0.0, min(1.0, score)), 2)


def rank_actions(*, actions: list[str], context: dict, forecast: dict) -> list[dict]:
    unique_actions: list[str] = []
    for action in actions:
        if action not in unique_actions:
            unique_actions.append(action)

    scored = [
        {
            "action": action,
            "score": _score_action(action=action, context=context, forecast=forecast),
        }
        for action in unique_actions
    ]

    scored.sort(key=lambda item: (-item["score"], item["action"]))

    for index, item in enumerate(scored, start=1):
        item["rank"] = index

    return scored
