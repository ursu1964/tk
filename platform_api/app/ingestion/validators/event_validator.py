from __future__ import annotations

REQUIRED_FIELDS = [
    "event_time",
    "source",
]


def validate_event_record(record: dict[str, str], row_number: int) -> list[str]:
    errors: list[str] = []

    for field in REQUIRED_FIELDS:
        value = record.get(field)
        if value is None or str(value).strip() == "":
            errors.append(f"row {row_number}: missing required field '{field}'")

    severity = str(record.get("severity", "")).strip().lower()
    if severity and severity not in {"critical", "high", "medium", "low", "warning", "info"}:
        errors.append(f"row {row_number}: invalid severity '{severity}'")

    return errors
