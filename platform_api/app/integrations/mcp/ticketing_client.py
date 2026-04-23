from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.core.config import settings
from app.integrations.mcp.base_client import BaseMcpClient
from app.models.incident import Incident


def _first_text(*values: Any) -> str | None:
    for value in values:
        if value is None:
            continue
        text = str(value).strip()
        if text:
            return text
    return None


def _format_timestamp(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def _history_entry(status: str, timestamp: datetime | None, note: str) -> dict[str, Any]:
    return {
        "status": status,
        "timestamp": _format_timestamp(timestamp),
        "note": note,
    }


class TicketingClient:
    def __init__(self, db: Session, base_client: BaseMcpClient | None = None) -> None:
        self.db = db
        self.base_client = base_client or BaseMcpClient(settings.MCP_TICKETING_URL, settings.MCP_TIMEOUT_SECONDS)

    def _remote_context(self, incident: Incident) -> dict[str, Any] | None:
        return self.base_client.get_json(f"/ticketing/incidents/{incident.number}/context")

    def incident_context(self, incident: Incident) -> dict[str, Any]:
        remote = self._remote_context(incident)
        if remote:
            remote.setdefault("source", "remote")
            return remote

        source_system = _first_text(incident.u_source_system, incident.business_service, "local-record")
        current_state = _first_text(incident.state, incident.incident_state, "unknown")
        assignment_group = _first_text(incident.assignment_group, "unassigned")
        assignee = _first_text(incident.assigned_to, "unassigned")

        history: list[dict[str, Any]] = []
        history.append(
            _history_entry(
                "opened",
                incident.opened_at,
                f"Ticket {incident.number} was opened in {source_system}.",
            )
        )

        if incident.work_notes:
            history.append(
                _history_entry(
                    "work_notes",
                    incident.sys_updated_on or incident.opened_at,
                    f"Work notes summarize the active handling: {incident.work_notes[:180].strip()}",
                )
            )

        if incident.comments:
            history.append(
                _history_entry(
                    "comments",
                    incident.sys_updated_on or incident.opened_at,
                    f"Comments capture ticket updates: {incident.comments[:180].strip()}",
                )
            )

        if incident.resolved_at:
            history.append(
                _history_entry(
                    "resolved",
                    incident.resolved_at,
                    f"The ticket reached a resolved state with close code {incident.close_code or 'n/a'}.",
                )
            )

        if incident.closed_at:
            history.append(
                _history_entry(
                    "closed",
                    incident.closed_at,
                    f"The ticket closed with notes: {(incident.close_notes or 'n/a')[:180].strip()}",
                )
            )

        return {
            "source": "local",
            "source_system": source_system,
            "ticket_number": incident.number,
            "external_state": current_state,
            "priority": incident.priority,
            "assignment_group": assignment_group,
            "assignee": assignee,
            "sync_status": "local-record",
            "summary": (
                f"Ticket {incident.number} is tracked from {source_system} and is currently {current_state}. "
                f"The handling path sits with {assignment_group} and {assignee}."
            ),
            "business_effect": (
                f"This ticket is anchored to {source_system}. That means the ticket history is visible locally, "
                f"and the current state is the best operational signal until a remote ticketing source is connected."
            ),
            "history": history,
        }
