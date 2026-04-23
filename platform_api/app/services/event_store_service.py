from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.events.catalog import EventEnvelope, validate_event_type


class EventStoreService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self._repo = None

    @staticmethod
    def _merge_trace_context(
        metadata: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        trace_context: dict[str, Any] | None = None,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        metadata_payload = dict(metadata or {})
        data_payload = dict(data or {})
        if trace_context:
            metadata_payload["trace_context"] = dict(trace_context)
            data_payload["trace_context"] = dict(trace_context)
        return metadata_payload, data_payload

    def _repository(self):
        if self._repo is None:
            from app.repositories.event_stream_repository import EventStreamRepository

            self._repo = EventStreamRepository(self.db)
        return self._repo

    def emit(
        self,
        *,
        event_type: str,
        environment: str = "dev",
        anchors: dict[str, Any] | None = None,
        status: str = "success",
        metadata: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        trace_context: dict[str, Any] | None = None,
        event_id: UUID | None = None,
        timestamp: datetime | None = None,
    ) -> dict[str, Any]:
        validate_event_type(event_type)
        from app.models.event_stream import EventStream

        merged_metadata, merged_data = self._merge_trace_context(metadata, data, trace_context)
        envelope = EventEnvelope(
            event_id=event_id or uuid4(),
            event_type=event_type,
            timestamp=timestamp or datetime.now(timezone.utc),
            environment=environment,
            anchors=anchors or {},
            status=status,
            metadata=merged_metadata,
            data=merged_data,
        )
        anchors_data = envelope.anchors.model_dump()
        for field in ("analysis_id", "job_id", "incident_id", "scenario_id", "workspace_id", "correlation_id"):
            if not anchors_data.get(field):
                anchors_data[field] = str(envelope.event_id)

        row = EventStream(
            event_id=envelope.event_id,
            event_type=envelope.event_type,
            timestamp=envelope.timestamp,
            environment=envelope.environment,
            anchors=anchors_data,
            status=envelope.status,
            event_metadata=envelope.metadata,
            data=envelope.data,
        )
        persisted = self._repository().append(row)
        try:
            from app.runtime.events.websocket_dispatcher import broadcast_runtime_event

            broadcast_runtime_event(
                {
                    "id": str(persisted.id),
                    "event_id": str(persisted.event_id),
                    "event_type": persisted.event_type,
                    "timestamp": persisted.timestamp.isoformat(),
                    "environment": persisted.environment,
                    "anchors": persisted.anchors,
                    "status": persisted.status,
                    "metadata": persisted.event_metadata,
                    "data": persisted.data,
                    "created_at": persisted.created_at.isoformat(),
                }
            )
        except Exception:
            pass
        return {
            "id": str(persisted.id),
            "event_id": str(persisted.event_id),
            "event_type": persisted.event_type,
            "timestamp": persisted.timestamp.isoformat(),
            "environment": persisted.environment,
            "anchors": persisted.anchors,
            "status": persisted.status,
            "metadata": persisted.event_metadata,
            "data": persisted.data,
            "created_at": persisted.created_at.isoformat(),
        }

    def list_stream(self, *, limit: int = 100, offset: int = 0, event_type: str | None = None) -> list[dict[str, Any]]:
        rows = self._repository().list_events(limit=limit, offset=offset, event_type=event_type)
        return [
            {
                "id": str(row.id),
                "event_id": str(row.event_id),
                "event_type": row.event_type,
                "timestamp": row.timestamp.isoformat(),
                "environment": row.environment,
                "anchors": row.anchors,
                "status": row.status,
                "metadata": row.event_metadata,
                "data": row.data,
                "created_at": row.created_at.isoformat(),
            }
            for row in rows
        ]

    @staticmethod
    def catalog(scope: str = "full") -> dict[str, list[str]]:
        from app.events.catalog import EVENT_CATALOG, PRODUCTION_CORE_EVENT_CATALOG

        catalog = PRODUCTION_CORE_EVENT_CATALOG if scope == "core" else EVENT_CATALOG
        return {category: list(values) for category, values in catalog.items()}
