from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from statistics import mean
from typing import Iterable

from sqlalchemy.orm import Session

from app.domain.correlation.correlation_confidence import calculate_correlation_confidence
from app.repositories.analytics_repository import AnalyticsRepository
from app.repositories.event_repository import EventRepository
from app.repositories.incident_repository import IncidentRepository


def _confidence_level(score: float) -> str:
    if score >= 0.85:
        return "strong"
    if score >= 0.6:
        return "moderate"
    return "weak"


def _parse_datetime(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


class CorrelationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.incident_repo = IncidentRepository(db)
        self.event_repo = EventRepository(db)
        self.analytics_repo = AnalyticsRepository(db)

    def _incident_confidence(self, incident) -> list[dict]:
        events = self.event_repo.list_by_incident(incident.sys_id)
        rows = []
        for event in events:
            score = calculate_correlation_confidence(incident=incident, event=event)
            rows.append(
                {
                    "event_id": str(event.id),
                    "score": score,
                    "level": _confidence_level(score),
                    "source": getattr(event, "source", None),
                    "event_time": getattr(event, "event_time", None),
                    "message": getattr(event, "message", None),
                }
            )
        return rows

    def _graph_for_group(
        self,
        *,
        correlation_id: str,
        incidents: Iterable,
        events: Iterable,
        confidence: float,
    ) -> dict:
        nodes = [
            {
                "id": f"correlation:{correlation_id}",
                "label": correlation_id,
                "kind": "correlation",
                "weight": confidence,
                "count": len(list(incidents)) + len(list(events)),
            }
        ]
        edges = []

        incident_list = list(incidents)
        event_list = list(events)
        for incident in incident_list:
            incident_confidence = self._incident_confidence(incident)
            score = mean([row["score"] for row in incident_confidence]) if incident_confidence else confidence
            nodes.append(
                {
                    "id": f"incident:{incident.sys_id}",
                    "label": incident.number,
                    "kind": "incident",
                    "weight": score,
                    "count": len(incident_confidence) or 1,
                }
            )
            edges.append(
                {
                    "source": f"correlation:{correlation_id}",
                    "target": f"incident:{incident.sys_id}",
                    "relation": "incident",
                }
            )

        for event in event_list:
            nodes.append(
                {
                    "id": f"event:{event.id}",
                    "label": event.source or str(event.id),
                    "kind": "event",
                    "weight": confidence,
                    "count": 1,
                }
            )
            edges.append(
                {
                    "source": f"correlation:{correlation_id}",
                    "target": f"event:{event.id}",
                    "relation": "event",
                }
            )

        return {"nodes": nodes, "edges": edges}

    def _build_group(self, correlation_id: str, incidents: list, events: list) -> dict | None:
        if not incidents and not events:
            return None

        confidence_rows = []
        for incident in incidents:
            confidence_rows.extend(self._incident_confidence(incident))

        confidence_scores = [row["score"] for row in confidence_rows]
        confidence = mean(confidence_scores) if confidence_scores else 0.0
        latest_event_time = max(
            (_parse_datetime(getattr(event, "event_time", None)) for event in events if getattr(event, "event_time", None)),
            default=None,
        )
        primary_incident = None
        if incidents:
            primary_incident = sorted(
                incidents,
                key=lambda item: (
                    getattr(item, "opened_at", None) or getattr(item, "sys_created_on", None) or datetime.min.replace(tzinfo=timezone.utc),
                    getattr(item, "number", ""),
                ),
                reverse=True,
            )[0]
        entity = (
            getattr(primary_incident, "correlation_display", None)
            if primary_incident is not None
            else None
        ) or (
            getattr(primary_incident, "number", None) if primary_incident is not None else None
        ) or (events[0].source if events else None) or correlation_id

        graph = self._graph_for_group(
            correlation_id=correlation_id,
            incidents=incidents,
            events=events,
            confidence=confidence,
        )

        return {
            "correlation_id": correlation_id,
            "entity": entity,
            "primary_incident_id": str(primary_incident.sys_id) if primary_incident is not None else None,
            "primary_incident_number": primary_incident.number if primary_incident is not None else None,
            "confidence": confidence,
            "confidence_level": _confidence_level(confidence),
            "incident_count": len(incidents),
            "event_count": len(events),
            "latest_event_time": latest_event_time,
            "incidents": [
                {
                    "incident_id": str(incident.sys_id),
                    "number": incident.number,
                    "priority": incident.priority,
                    "state": incident.state,
                    "confidence": mean([row["score"] for row in self._incident_confidence(incident)]) if self._incident_confidence(incident) else confidence,
                    "confidence_level": _confidence_level(
                        mean([row["score"] for row in self._incident_confidence(incident)]) if self._incident_confidence(incident) else confidence
                    ),
                }
                for incident in incidents
            ],
            "events": [
                {
                    "event_id": str(event.id),
                    "source": getattr(event, "source", None),
                    "severity": getattr(event, "severity", None),
                    "message": getattr(event, "message", None),
                    "event_time": getattr(event, "event_time", None),
                }
                for event in events
            ],
            "graph": graph,
            "checks": [
                f"{len(incidents)} incident(s) linked",
                f"{len(events)} event(s) linked",
                f"confidence {round(confidence * 100)}%",
            ],
        }

    def list_correlations(
        self,
        *,
        limit: int = 50,
        confidence_min: float = 0.0,
        entity: str | None = None,
        start_at: datetime | None = None,
        end_at: datetime | None = None,
    ) -> dict:
        incidents = list(self.incident_repo.list_incidents(limit=1000))
        groups: dict[str, dict[str, list]] = defaultdict(lambda: {"incidents": [], "events": []})

        for incident in incidents:
            if not incident.correlation_id:
                continue
            groups[str(incident.correlation_id)]["incidents"].append(incident)

        items = []
        confidence_values = []
        for correlation_id, group in groups.items():
            events = list(self.event_repo.get_by_correlation_id(correlation_id))
            group["events"] = events
            built = self._build_group(correlation_id, group["incidents"], group["events"])
            if not built:
                continue

            created_at = built.get("latest_event_time") or (
                getattr(group["incidents"][0], "opened_at", None) if group["incidents"] else None
            )
            created_at = _parse_datetime(created_at)
            if start_at and created_at and created_at < start_at:
                continue
            if end_at and created_at and created_at > end_at:
                continue
            if built["confidence"] < confidence_min:
                continue
            if entity:
                haystack = " ".join(
                    [
                        correlation_id,
                        built.get("entity") or "",
                        built.get("primary_incident_number") or "",
                        " ".join(event.get("source") or "" for event in built.get("events", [])),
                    ]
                ).lower()
                if entity.lower() not in haystack:
                    continue

            confidence_values.append(float(built["confidence"]))
            items.append(built)
            if len(items) >= limit:
                break

        summary = {
            "total_correlations": len(groups),
            "total_incidents": sum(len(group["incidents"]) for group in groups.values()),
            "total_events": sum(len(group["events"]) for group in groups.values()),
            "average_confidence": mean(confidence_values) if confidence_values else 0.0,
        }
        return {"summary": summary, "items": items}

    def get_incident_correlations(self, incident_id) -> dict:
        incident = self.incident_repo.get_by_sys_id(incident_id)
        if incident is None:
            return {}
        if not incident.correlation_id:
            return {
                "incident_id": str(incident.sys_id),
                "incident_number": incident.number,
                "correlation_id": None,
                "confidence_summary": {"average": 0.0, "maximum": 0.0, "minimum": 0.0, "count": 0},
                "confidence": [],
                "related_incidents": [],
                "related_events": [],
                "graph": {"nodes": [], "edges": []},
                "checks": ["incident has no correlation_id"],
            }

        incidents = list(self.incident_repo.get_by_correlation_id(incident.correlation_id))
        events = list(self.event_repo.get_by_correlation_id(incident.correlation_id))
        confidence = self._incident_confidence(incident)
        scores = [row["score"] for row in confidence]
        summary = {
            "average": mean(scores) if scores else 0.0,
            "maximum": max(scores) if scores else 0.0,
            "minimum": min(scores) if scores else 0.0,
            "count": len(scores),
        }
        graph = self._graph_for_group(
            correlation_id=str(incident.correlation_id),
            incidents=incidents,
            events=events,
            confidence=float(summary["average"]),
        )
        related_incidents = [
            {
                "incident_id": str(row.sys_id),
                "number": row.number,
                "priority": row.priority,
                "state": row.state,
                "confidence": summary["average"],
                "confidence_level": _confidence_level(float(summary["average"])),
            }
            for row in incidents
        ]
        related_events = [
            {
                "event_id": str(event.id),
                "source": getattr(event, "source", None),
                "severity": getattr(event, "severity", None),
                "message": getattr(event, "message", None),
                "event_time": getattr(event, "event_time", None),
            }
            for event in events
        ]
        return {
            "incident_id": str(incident.sys_id),
            "incident_number": incident.number,
            "correlation_id": incident.correlation_id,
            "confidence_summary": summary,
            "confidence": confidence,
            "related_incidents": related_incidents,
            "related_events": related_events,
            "graph": graph,
            "checks": [
                f"{len(incidents)} incident(s) linked",
                f"{len(events)} event(s) linked",
                f"{len(confidence)} confidence row(s)",
            ],
        }
