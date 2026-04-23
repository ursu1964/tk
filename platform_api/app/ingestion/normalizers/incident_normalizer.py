from __future__ import annotations

from datetime import datetime


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped if stripped else None


def _to_int(value: str | None) -> int | None:
    cleaned = _clean(value)
    if cleaned is None:
        return None
    return int(cleaned)


def _to_bool(value: str | None) -> bool:
    cleaned = (_clean(value) or "").lower()
    return cleaned in {"true", "1", "yes", "y"}


def _to_datetime(value: str | None) -> datetime | None:
    cleaned = _clean(value)
    if cleaned is None:
        return None

    return datetime.fromisoformat(cleaned)


def normalize_incident_record(record: dict[str, str]) -> dict:
    return {
        "number": _clean(record.get("number")),
        "sys_created_by": _clean(record.get("sys_created_by")),
        "sys_updated_by": _clean(record.get("sys_updated_by")),
        "category": (_clean(record.get("category")) or "").lower() or None,
        "subcategory": (_clean(record.get("subcategory")) or "").lower() or None,
        "business_service": _clean(record.get("business_service")),
        "service_offering": _clean(record.get("service_offering")),
        "cmdb_ci": _clean(record.get("cmdb_ci")),
        "assignment_group": _clean(record.get("assignment_group")),
        "assigned_to": _clean(record.get("assigned_to")),
        "state": _clean(record.get("state")),
        "incident_state": _clean(record.get("incident_state")),
        "active": _to_bool(record.get("active")) if record.get("active") is not None else True,
        "reopen_count": _to_int(record.get("reopen_count")) or 0,
        "impact": _to_int(record.get("impact")),
        "urgency": _to_int(record.get("urgency")),
        "priority": _to_int(record.get("priority")),
        "short_description": _clean(record.get("short_description")),
        "description": _clean(record.get("description")),
        "work_notes": _clean(record.get("work_notes")),
        "comments": _clean(record.get("comments")),
        "close_notes": _clean(record.get("close_notes")),
        "close_code": _clean(record.get("close_code")),
        "opened_at": _to_datetime(record.get("opened_at")),
        "resolved_at": _to_datetime(record.get("resolved_at")),
        "closed_at": _to_datetime(record.get("closed_at")),
        "due_date": _to_datetime(record.get("due_date")),
        "sla_due": _to_datetime(record.get("sla_due")),
        "business_duration": _to_int(record.get("business_duration")),
        "calendar_duration": _to_int(record.get("calendar_duration")),
        "parent_incident": _clean(record.get("parent_incident")),
        "problem_id": _clean(record.get("problem_id")),
        "change_request": _clean(record.get("change_request")),
        "caused_by": _clean(record.get("caused_by")),
        "related_records": _clean(record.get("related_records")),
        "correlation_id": _clean(record.get("correlation_id")),
        "correlation_display": _clean(record.get("correlation_display")),
        "u_alert_id": _clean(record.get("u_alert_id")),
        "u_source_system": _clean(record.get("u_source_system")),
        "sys_created_on": _to_datetime(record.get("sys_created_on")),
        "sys_updated_on": _to_datetime(record.get("sys_updated_on")),
    }
