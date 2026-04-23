from __future__ import annotations

import json
from datetime import datetime, timezone
import uuid

from app.agents.coordinator import Coordinator
from app.core.logging import get_logger
from app.ai.memory.retriever import build_memory_query_text, build_query_embedding_from_text, retrieve_similar_memories
from app.models.audit_log import AuditLog
from app.repositories.audit_log_repository import AuditLogRepository
from app.services.autonomy_service import AutonomyService
from app.services.slack_service import SlackService
from app.services.policy_gateway import PolicyGateway
from app.runtime.autonomy.execution_engine import rollback as rollback_action
from app.temporal.activities.actions import execute_action

logger = get_logger(__name__)


class ActionCenterService:
    def __init__(self, db, tenant_id: str | None = None) -> None:
        self.db = db
        self.tenant_id = tenant_id
        self.autonomy = AutonomyService(db, tenant_id=tenant_id)
        self.coordinator = Coordinator(db)
        self.slack = SlackService()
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

    def _retrieve_similar_memories(self, payload: dict, trace_context: dict) -> tuple[str, list[dict]]:
        memory_query = build_memory_query_text(
            payload.get("text"),
            payload.get("summary"),
            " ".join(str(signal) for signal in (payload.get("signals") or []) if signal),
            trace_context.get("ticketing_context", {}).get("summary") if isinstance(trace_context.get("ticketing_context"), dict) else None,
            trace_context.get("ticketing_context", {}).get("business_effect") if isinstance(trace_context.get("ticketing_context"), dict) else None,
            trace_context.get("cmdb_context", {}).get("business_effect") if isinstance(trace_context.get("cmdb_context"), dict) else None,
            trace_context.get("observability_context", {}).get("summary") if isinstance(trace_context.get("observability_context"), dict) else None,
            payload.get("incident_id"),
        )
        incident_id = str(payload.get("incident_id") or "")
        if not memory_query and not incident_id:
            return "", []
        memories = retrieve_similar_memories(
            db=self.db,
            query_text=memory_query,
            query_embedding=build_query_embedding_from_text(
                payload.get("text"),
                payload.get("summary"),
                payload.get("signals"),
                trace_context.get("ticketing_context", {}).get("summary") if isinstance(trace_context.get("ticketing_context"), dict) else None,
                trace_context.get("ticketing_context", {}).get("business_effect") if isinstance(trace_context.get("ticketing_context"), dict) else None,
                trace_context.get("cmdb_context", {}).get("business_effect") if isinstance(trace_context.get("cmdb_context"), dict) else None,
                trace_context.get("observability_context", {}).get("summary") if isinstance(trace_context.get("observability_context"), dict) else None,
                payload.get("incident_id"),
            ),
            incident_id=incident_id or None,
            limit=5,
        )
        return memory_query, memories

    def _audit(
        self,
        *,
        action: str,
        entity_type: str,
        status: str,
        source: str,
        details: dict,
    ) -> None:
        self.audit.create(
            AuditLog(
                action=action,
                entity_type=entity_type,
                status=status,
                source=source,
                details=json.dumps(details, sort_keys=True, default=str),
            )
        )

    def run_analysis(self, payload: dict) -> dict:
        analysis_id = str(payload.get("analysis_id") or uuid.uuid4())
        trace_context = self._trace_context(payload)
        memory_query, retrieved_memories = self._retrieve_similar_memories(payload, trace_context)
        trace_context["memory_query"] = memory_query
        if retrieved_memories:
            trace_context["retrieved_memories"] = retrieved_memories
        payload = {**payload, "retrieved_memories": retrieved_memories, "memory_query": memory_query}
        self._audit(
            action="analysis_run",
            entity_type="action_center",
            status="started",
            source="action_center",
            details={
                "analysis_id": analysis_id,
                "incident_id": payload.get("incident_id"),
                "scenario_id": payload.get("scenario_id"),
                "workspace_id": payload.get("workspace_id"),
                "retrieved_memory_count": len(retrieved_memories),
                "trace_context": trace_context,
            },
        )
        dashboard = self.autonomy.evaluate_decisions(
            context_override={**payload, "analysis_id": analysis_id, "trace_context": trace_context}
        )
        selected_action = dashboard["decisions"][0]["action"] if dashboard["decisions"] else None
        trace = {
            "analysis_id": analysis_id,
            "incident_id": payload.get("incident_id"),
            "scenario_id": payload.get("scenario_id"),
            "workspace_id": payload.get("workspace_id"),
            "workflow_id": payload.get("workflow_id"),
            "trace_context": trace_context,
        }
        self._audit(
            action="analysis_run",
            entity_type="action_center",
            status="completed",
            source="action_center",
            details={
                "analysis_id": analysis_id,
                "selected_action": selected_action,
                "decision_count": len(dashboard.get("decisions", [])),
                "retrieved_memory_count": len(retrieved_memories),
                "trace": trace,
                "trace_context": trace_context,
            },
        )
        return {
            "analysis_id": analysis_id,
            "dashboard": dashboard,
            "selected_action": selected_action,
            "trace": trace,
            "trace_context": trace_context,
        }

    def execute(self, payload: dict) -> dict:
        action = str(payload.get("action") or "")
        if not action:
            raise ValueError("action is required")

        action_id = str(payload.get("action_id") or uuid.uuid4())
        execution_id = str(uuid.uuid4())
        analysis_id = payload.get("analysis_id")
        advisory_id = payload.get("advisory_id")
        incident_id = payload.get("incident_id")
        trace_context = self._trace_context(payload)
        context = dict(payload.get("context") or {})
        context.update(
            {
                "analysis_id": analysis_id,
                "advisory_id": advisory_id,
                "action_id": action_id,
                "execution_id": execution_id,
                "incident_id": incident_id,
                "trace_context": trace_context,
            }
        )
        result = execute_action(
            {
                "action": action,
                "context": context,
                "approved": bool(payload.get("approved", False)),
                "actor": payload.get("actor"),
                "trace_context": trace_context,
                "db": self.db,
            }
        )
        verification = {
            "verified": bool(result.get("success")),
            "reason": "execution returned success" if result.get("success") else "execution did not return success",
        }
        slack_dispatch = {"status": "skipped", "reason": "notify_slack disabled"}
        if payload.get("notify_slack", True):
            slack_dispatch = self.slack.dispatch(
                {
                    "text": f"Agent action {action} {result.get('status')} for incident {incident_id or 'n/a'}",
                    "attachments": [
                        {
                            "color": "good" if result.get("status") == "executed" else "danger",
                            "fields": [
                                {"title": "Action ID", "value": action_id, "short": True},
                                {"title": "Execution ID", "value": execution_id, "short": True},
                                {"title": "Analysis ID", "value": analysis_id or "n/a", "short": True},
                                {"title": "Incident ID", "value": incident_id or "n/a", "short": True},
                            ],
                        }
                    ],
                }
            )
        trace = {
            "analysis_id": analysis_id,
            "advisory_id": advisory_id,
            "action_id": action_id,
            "execution_id": execution_id,
            "incident_id": incident_id,
            "trace_context": trace_context,
        }
        self._audit(
            action="agent_execute",
            entity_type="action_center",
            status=str(result.get("status", "unknown")),
            source="action_center",
            details={
                "action_id": action_id,
                "execution_id": execution_id,
                "analysis_id": analysis_id,
                "advisory_id": advisory_id,
                "incident_id": incident_id,
                "approved": bool(payload.get("approved", False)),
                "verification": verification,
                "result": result,
                "trace_context": trace_context,
            },
        )
        logger.info("agent action completed: %s", trace)
        return {
            "action_id": action_id,
            "execution_id": execution_id,
            "analysis_id": analysis_id,
            "advisory_id": advisory_id,
            "incident_id": incident_id,
            "action": action,
            "status": result.get("status", "unknown"),
            "verification": verification,
            "result": result,
            "slack_dispatch": slack_dispatch,
            "trace": trace,
            "trace_context": trace_context,
        }

    def request_rollback(self, payload: dict) -> dict:
        action_id = str(payload.get("action_id") or uuid.uuid4())
        execution_id = str(payload.get("execution_id") or uuid.uuid4())
        action = str(payload.get("action") or "")
        analysis_id = payload.get("analysis_id")
        advisory_id = payload.get("advisory_id")
        incident_id = payload.get("incident_id")
        trace_context = self._trace_context(payload)
        context = dict(payload.get("context") or {})
        context.update(
            {
                "analysis_id": analysis_id,
                "advisory_id": advisory_id,
                "action_id": action_id,
                "execution_id": execution_id,
                "incident_id": incident_id,
                "trace_context": trace_context,
            }
        )
        result = rollback_action(
            action,
            context,
            db=self.db,
            envelope=PolicyGateway().build_envelope(
                action=action,
                context=context,
                approved=True,
                actor=payload.get("actor"),
            ),
        )
        verification = {
            "verified": bool(result.get("success")),
            "reason": "rollback returned success" if result.get("success") else "rollback did not return success",
        }
        trace = {
            "analysis_id": analysis_id,
            "advisory_id": advisory_id,
            "action_id": action_id,
            "execution_id": execution_id,
            "incident_id": incident_id,
            "action": action,
            "trace_context": trace_context,
        }
        slack_dispatch = {"status": "skipped", "reason": "notify_slack disabled"}
        if payload.get("notify_slack", True):
            slack_dispatch = self.slack.dispatch(
                {
                    "text": f"Rollback {result.get('status', 'requested')} for action {action_id} on incident {incident_id or 'n/a'}",
                    "attachments": [
                        {
                            "color": "warning",
                            "fields": [
                                {"title": "Action ID", "value": action_id, "short": True},
                                {"title": "Execution ID", "value": execution_id, "short": True},
                                {"title": "Action", "value": action or "n/a", "short": True},
                                {"title": "Reason", "value": payload.get("reason") or "Operator requested rollback", "short": False},
                            ],
                        }
                    ],
                }
            )
        self._audit(
            action="agent_rollback",
            entity_type="action_center",
            status=str(result.get("status", "requested")),
            source="action_center",
            details={
                "action_id": action_id,
                "execution_id": execution_id,
                "action": action,
                "analysis_id": analysis_id,
                "advisory_id": advisory_id,
                "incident_id": incident_id,
                "trace_context": trace_context,
                "reason": payload.get("reason"),
                "verification": verification,
                "result": result,
            },
        )
        return {
            "action_id": action_id,
            "execution_id": execution_id,
            "action": action,
            "analysis_id": analysis_id,
            "advisory_id": advisory_id,
            "incident_id": incident_id,
            "status": str(result.get("status", "requested")),
            "verification": verification,
            "result": result,
            "trace": trace,
            "slack_dispatch": slack_dispatch,
            "trace_context": trace_context,
        }

    def run_alert_flow(self, payload: dict) -> dict:
        trace_context = self._trace_context(payload)
        analysis = self.run_analysis({**payload, "trace_context": trace_context})
        action = str(payload.get("action") or analysis.get("selected_action") or "")
        if not action:
            return {"analysis": analysis, "execution": None}
        execution = self.execute(
            {
                **payload,
                "analysis_id": analysis["analysis_id"],
                "action": action,
                "approved": bool(payload.get("approved", False)),
                "notify_slack": payload.get("notify_slack", True),
                "trace_context": trace_context,
            }
        )
        self._audit(
            action="alert_flow",
            entity_type="action_center",
            status="completed",
            source="webhook",
            details={
                "analysis_id": analysis["analysis_id"],
                "action": action,
                "has_execution": execution is not None,
                "trace_context": trace_context,
            },
        )
        return {"analysis": analysis, "execution": execution, "trace_context": trace_context}
