from __future__ import annotations


def rank_actions(state: dict, actions: list[dict]) -> list[dict]:
    ranked: list[dict] = []
    global_state = state.get("global", {})
    chaos = float(global_state.get("chaos_score", 0.0))
    pressure = float(global_state.get("forecast_pressure", 0.0))

    for action in actions:
        score = 0.0
        action_type = action.get("action_type")
        if action_type == "RECOMMEND_RESOLUTION_ORDER":
            score += chaos * 0.55
        elif action_type == "RUN_DEEP_ANALYSIS":
            score += chaos * 0.35 + pressure * 0.01
        elif action_type == "SIMULATE_FIX_ORDER":
            score += chaos * 0.45
        elif action_type == "RECOMMEND_CHANGE_FREEZE":
            score += chaos * 0.3
        elif action_type == "RECOMMEND_SCALE_WORKERS":
            score += pressure * 0.02
        else:
            score += 0.05

        ranked.append({**action, "score": round(score, 4)})

    ranked.sort(key=lambda item: item["score"], reverse=True)
    return ranked

