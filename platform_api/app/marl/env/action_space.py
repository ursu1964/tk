from __future__ import annotations

from enum import Enum
from typing import Any, TypedDict


class ActionType(str, Enum):
    FOCUS_ROOT_CANDIDATE = "FOCUS_ROOT_CANDIDATE"
    RUN_DEEP_ANALYSIS = "RUN_DEEP_ANALYSIS"
    SIMULATE_FIX_ORDER = "SIMULATE_FIX_ORDER"
    RECOMMEND_RESOLUTION_ORDER = "RECOMMEND_RESOLUTION_ORDER"
    RECOMMEND_CHANGE_FREEZE = "RECOMMEND_CHANGE_FREEZE"
    RECOMMEND_SCALE_WORKERS = "RECOMMEND_SCALE_WORKERS"
    DO_NOTHING = "DO_NOTHING"


class ActionPayload(TypedDict, total=False):
    action_type: str
    target_node_id: str | None
    target_scope: str | None
    parameters: dict[str, Any]


ACTIONS = tuple(item.value for item in ActionType)


def default_action_catalog() -> list[ActionPayload]:
    return [
        {
            "action_type": ActionType.FOCUS_ROOT_CANDIDATE.value,
            "target_node_id": None,
            "target_scope": "service",
            "parameters": {},
        },
        {
            "action_type": ActionType.RUN_DEEP_ANALYSIS.value,
            "target_node_id": None,
            "target_scope": "analysis",
            "parameters": {"mode": "causality_plus_entropy"},
        },
        {
            "action_type": ActionType.SIMULATE_FIX_ORDER.value,
            "target_node_id": None,
            "target_scope": "simulation",
            "parameters": {"strategy": "root_first"},
        },
        {
            "action_type": ActionType.RECOMMEND_RESOLUTION_ORDER.value,
            "target_node_id": None,
            "target_scope": "ticket_cluster",
            "parameters": {},
        },
        {
            "action_type": ActionType.RECOMMEND_CHANGE_FREEZE.value,
            "target_node_id": None,
            "target_scope": "environment",
            "parameters": {},
        },
        {
            "action_type": ActionType.RECOMMEND_SCALE_WORKERS.value,
            "target_node_id": None,
            "target_scope": "workers",
            "parameters": {"queue_name": "analysis_queue"},
        },
        {
            "action_type": ActionType.DO_NOTHING.value,
            "target_node_id": None,
            "target_scope": None,
            "parameters": {},
        },
    ]


def validate_action(action: ActionPayload) -> None:
    if action["action_type"] not in ACTIONS:
        raise ValueError(f"Unsupported action_type={action['action_type']}")
