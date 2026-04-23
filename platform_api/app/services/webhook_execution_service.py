from __future__ import annotations

import json

from app.agents.coordinator import Coordinator
from app.core.logging import get_logger
from app.models.audit_log import AuditLog
from app.repositories.audit_log_repository import AuditLogRepository

logger = get_logger(__name__)


class WebhookExecutionService:
    def __init__(self, db) -> None:
        self.db = db
        self.coordinator = Coordinator(db)
        self.audit = AuditLogRepository(db)

    def _trace_context(self, payload: dict) -> dict:
        trace_context = dict(payload.get("trace_context") or {})
        request_id = trace_context.get("request_id") or payload.get("request_id")
        correlation_id = trace_context.get("correlation_id") or payload.get("correlation_id")
        if request_id:
            trace_context["request_id"] = str(request_id)
        if correlation_id:
            trace_context["correlation_id"] = str(correlation_id)
        return trace_context

    def execute(self, payload: dict) -> dict:
        trace_context = self._trace_context(payload)
        self.audit.create(
            AuditLog(
                action="webhook_received",
                entity_type="agent_execution",
                status="received",
                source=str(payload.get("source") or "webhook"),
                details=json.dumps(
                    {
                        "event_type": payload.get("type"),
                        "payload_keys": sorted((payload.get("payload") or {}).keys()),
                        "trace_context": trace_context,
                    },
                    sort_keys=True,
                    default=str,
                ),
            )
        )
        agent_result = self.coordinator.handle_event({**payload, "trace_context": trace_context})
        logger.info("webhook execution completed: %s", {"event_type": payload.get("type")})
        self.audit.create(
            AuditLog(
                action="webhook_completed",
                entity_type="agent_execution",
                status="completed",
                source=str(payload.get("source") or "webhook"),
                details=json.dumps(
                    {
                        "event_type": payload.get("type"),
                        "accepted": True,
                        "result_keys": sorted(agent_result.keys()) if isinstance(agent_result, dict) else [],
                        "trace_context": trace_context,
                    },
                    sort_keys=True,
                    default=str,
                ),
            )
        )
        return {
            "accepted": True,
            "event_type": payload.get("type", "unknown"),
            "source": payload.get("source", "unknown"),
            "agent_result": agent_result,
            "trace_context": trace_context,
        }
