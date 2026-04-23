from __future__ import annotations

from datetime import datetime, timezone

from app.models.incident import Incident


def map_incident_record_to_model(data: dict) -> Incident:
    now = datetime.now(timezone.utc)

    return Incident(
        number=data["number"],
        sys_created_on=data.get("sys_created_on") or now,
        sys_created_by=data.get("sys_created_by") or "import_job",
        sys_updated_on=data.get("sys_updated_on") or now,
        sys_updated_by=data.get("sys_updated_by") or "import_job",
        category=data.get("category"),
        subcategory=data.get("subcategory"),
        business_service=data.get("business_service"),
        service_offering=data.get("service_offering"),
        cmdb_ci=data.get("cmdb_ci"),
        assignment_group=data.get("assignment_group"),
        assigned_to=data.get("assigned_to"),
        state=data.get("state"),
        incident_state=data.get("incident_state"),
        active=data.get("active", True),
        reopen_count=data.get("reopen_count", 0),
        impact=data.get("impact"),
        urgency=data.get("urgency"),
        priority=data.get("priority"),
        short_description=data.get("short_description"),
        description=data.get("description"),
        work_notes=data.get("work_notes"),
        comments=data.get("comments"),
        close_notes=data.get("close_notes"),
        close_code=data.get("close_code"),
        opened_at=data.get("opened_at"),
        resolved_at=data.get("resolved_at"),
        closed_at=data.get("closed_at"),
        due_date=data.get("due_date"),
        sla_due=data.get("sla_due"),
        business_duration=data.get("business_duration"),
        calendar_duration=data.get("calendar_duration"),
        parent_incident=data.get("parent_incident"),
        problem_id=data.get("problem_id"),
        change_request=data.get("change_request"),
        caused_by=data.get("caused_by"),
        related_records=data.get("related_records"),
        correlation_id=data.get("correlation_id"),
        correlation_display=data.get("correlation_display"),
        u_alert_id=data.get("u_alert_id"),
        u_source_system=data.get("u_source_system"),
    )
