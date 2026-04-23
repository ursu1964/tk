from __future__ import annotations


def validate_application_record(record: dict[str, str], row_number: int) -> list[str]:
    errors: list[str] = []

    name = str(record.get("name", "")).strip()
    if not name:
        errors.append(f"row {row_number}: missing required field 'name'")

    return errors
