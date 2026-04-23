from __future__ import annotations


VALID_STATES = {
    "internal_draft",
    "review_only",
    "approved_internal",
    "released",
    "blocked",
    "superseded",
}


def next_distribution_state(*, current_state: str | None, requested_action: str, release_allowed: bool) -> str:
    current = current_state or "internal_draft"

    if requested_action == "block":
        return "blocked"

    if requested_action == "mark_review":
        return "review_only"

    if requested_action == "approve_internal":
        return "approved_internal"

    if requested_action == "release":
        if current == "superseded":
            return current
        return "released" if release_allowed else "blocked"

    if requested_action == "supersede":
        return "superseded"

    return current
