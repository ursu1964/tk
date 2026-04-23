from __future__ import annotations


ROLE_ACTIONS = {
    "viewer": {"preview", "history"},
    "operator": {"preview", "history", "generate_snapshot"},
    "reviewer": {"preview", "history", "generate_snapshot", "run_governance", "compare"},
    "manager": {"preview", "history", "generate_snapshot", "run_governance", "compare", "approve", "release", "request_override"},
    "admin": {
        "preview",
        "history",
        "generate_snapshot",
        "run_governance",
        "compare",
        "approve",
        "release",
        "request_override",
        "force_override",
    },
}


def get_allowed_actions(role: str) -> list[str]:
    return sorted(list(ROLE_ACTIONS.get(role, ROLE_ACTIONS["viewer"])))


def can_perform(role: str, action: str) -> bool:
    return action in ROLE_ACTIONS.get(role, ROLE_ACTIONS["viewer"])
