from __future__ import annotations


REQUIRED_FIELDS = [
    "number",
    "opened_at",
]


def validate_incident_record(record: dict[str, str], row_number: int) -> list[str]:
    errors: list[str] = []

    for field in REQUIRED_FIELDS:
        value = record.get(field)
        if value is None or str(value).strip() == "":
            errors.append(f"row {row_number}: missing required field '{field}'")

    number = str(record.get("number", "")).strip()
    if number and not number.startswith("INC"):
        errors.append(f"row {row_number}: invalid incident number '{number}'")

    priority = str(record.get("priority", "")).strip()
    if priority:
        try:
            p = int(priority)
            if p < 1 or p > 5:
                errors.append(f"row {row_number}: priority must be between 1 and 5")
        except ValueError:
            errors.append(f"row {row_number}: priority must be an integer")

    impact = str(record.get("impact", "")).strip()
    if impact:
        try:
            i = int(impact)
            if i < 1 or i > 3:
                errors.append(f"row {row_number}: impact must be between 1 and 3")
        except ValueError:
            errors.append(f"row {row_number}: impact must be an integer")

    urgency = str(record.get("urgency", "")).strip()
    if urgency:
        try:
            u = int(urgency)
            if u < 1 or u > 3:
                errors.append(f"row {row_number}: urgency must be between 1 and 3")
        except ValueError:
            errors.append(f"row {row_number}: urgency must be an integer")

    return errors
