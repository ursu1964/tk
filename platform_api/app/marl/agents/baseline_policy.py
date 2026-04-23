from __future__ import annotations


def select_actions(state: dict) -> list[dict]:
    global_state = state.get("global", {})
    chaos = float(global_state.get("chaos_score", 0.0))
    pressure = float(global_state.get("forecast_pressure", 0.0))

    if chaos >= 0.85:
        return [
            {"action_type": "RECOMMEND_RESOLUTION_ORDER", "target_node_id": _target_node(state), "target_scope": "service", "parameters": {}},
            {"action_type": "RECOMMEND_CHANGE_FREEZE", "target_node_id": _target_node(state), "target_scope": "environment", "parameters": {}},
        ]
    if chaos >= 0.65 or pressure >= 70.0:
        return [
            {"action_type": "RUN_DEEP_ANALYSIS", "target_node_id": _target_node(state), "target_scope": "analysis", "parameters": {}},
            {"action_type": "SIMULATE_FIX_ORDER", "target_node_id": _target_node(state), "target_scope": "simulation", "parameters": {}},
        ]
    return [{"action_type": "DO_NOTHING", "target_node_id": "none", "target_scope": "system", "parameters": {}}]


def _target_node(state: dict) -> str:
    nodes = state.get("nodes", {})
    if not nodes:
        return "unknown"
    return max(nodes.items(), key=lambda item: float(item[1].get("chaos_score", 0.0)))[0]

