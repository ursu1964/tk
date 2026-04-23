from __future__ import annotations

import re
from typing import Any


EVENT_TYPE_RE = re.compile(r"^[A-Z][A-Za-z0-9]+(?:\.[A-Z][A-Za-z0-9]+){1,2}$")
REQUIRED_FIELDS = ("event_id", "event_type", "timestamp", "anchors", "status", "data")
REQUIRED_ANCHORS = ("analysis_id", "scenario_id", "workspace_id", "job_id")


def validate_marl_event(record: dict[str, Any], row_number: int = 1) -> list[str]:
    errors: list[str] = []
    for field in REQUIRED_FIELDS:
        value = record.get(field)
        if value is None or value == "":
            errors.append(f"row {row_number}: missing required field '{field}'")

    event_type = str(record.get("event_type", "")).strip()
    if event_type and not EVENT_TYPE_RE.match(event_type):
        errors.append(f"row {row_number}: invalid event_type '{event_type}'")

    anchors = record.get("anchors")
    if not isinstance(anchors, dict):
        errors.append(f"row {row_number}: anchors must be an object")
    else:
        for field in REQUIRED_ANCHORS:
            if not anchors.get(field):
                errors.append(f"row {row_number}: missing required anchor '{field}'")

    status = str(record.get("status", "")).strip().lower()
    if status and status not in {"success", "failed", "pending", "running"}:
        errors.append(f"row {row_number}: invalid status '{status}'")

    return errors
