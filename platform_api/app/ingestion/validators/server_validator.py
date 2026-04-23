from __future__ import annotations


def validate_server_record(record: dict[str, str], row_number: int) -> list[str]:
    errors: list[str] = []

    hostname = str(record.get("hostname", "")).strip()
    if not hostname:
        errors.append(f"row {row_number}: missing required field 'hostname'")

    environment = str(record.get("environment", "")).strip().lower()
    if environment and environment not in {"prod", "production", "dev", "test", "qa", "stage", "staging"}:
        errors.append(f"row {row_number}: invalid environment '{environment}'")

    return errors
