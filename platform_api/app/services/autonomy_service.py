from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.domain.autonomy.action_contracts import MARL_TO_AUTONOMY_ACTION_MAP
from app.runtime.autonomy.decision_layer import build_decision_preview
from app.runtime.autonomy.decision_engine import decide
from app.runtime.autonomy.execution_engine import execute
from app.runtime.autonomy.feedback_loop import build_feedback_record
from app.domain.autonomy.action_ranker import rank_actions
from app.services.autonomy_ml_service import AutonomyMlService
from app.services.observability_service import ObservabilityService
from app.models.autonomy_action_event import AutonomyActionEvent
from app.models.autonomy_approval_request import AutonomyApprovalRequest
from app.models.autonomy_shadow_decision import AutonomyShadowDecision
from app.repositories.analytics_repository import AnalyticsRepository
from app.repositories.autonomy_repository import AutonomyRepository
from app.repositories.tenant_repository import TenantRepository
from app.services.analytics_service import AnalyticsService
from app.services.policy_gateway import PolicyGateway
from app.services.runtime_health_service import RuntimeHealthService
from app.temporal.client import signal_workflow_sync, temporal_ready


class AutonomyService:
    def __init__(self, db: Session, tenant_id: str | None = None) -> None:
        self.db = db
        self.tenant_id = tenant_id or settings.DEFAULT_TENANT_ID
        self.repo = AutonomyRepository(db, tenant_id=self.tenant_id)
        self.analytics_repo = AnalyticsRepository(db)
        self.analytics_service = AnalyticsService(self.analytics_repo, tenant_id=self.tenant_id)
        self.tenant_repo = TenantRepository(db)
        self.health_service = RuntimeHealthService(db)
        self.ml_service = AutonomyMlService(db)
        self.observability_service = ObservabilityService(db, tenant_id=self.tenant_id)
        self.policy_gateway = PolicyGateway()

    def build_context(self, overrides: dict | None = None) -> dict:
        summary = self.analytics_service.get_summary()
        pressure = int(summary.get("total_pressure", 0) or 0)
        open_incidents = int(summary.get("total_open_incidents", 0) or 0)
        sla_breaches = int(summary.get("total_sla_breaches", 0) or 0)
        health = self.health_service.get_ready()
        observability = self.observability_service.get_status()
        ml = self.ml_service.build_insights(record=False)
        forecast_points = ml["forecast"].get("points", [])
        next_forecast_pressure = float(forecast_points[0]["value"]) if forecast_points else float(ml["forecast"].get("peak", 0) or 0)
        tenant = self.tenant_repo.get(self.tenant_id)
        tenant_config = tenant.config if tenant and isinstance(tenant.config, dict) else {}

        chaos_score = min(1.0, round((pressure / 100.0) + (sla_breaches / 50.0), 2))
        instability = min(
            1.0,
            round(
                chaos_score * 0.6
                + (0.2 if not health.get("ready", False) else 0.0)
                + (0.1 if not health.get("provider_ok", False) else 0.0),
                2,
            ),
        )

        if pressure > 80 or open_incidents > 20:
            zone = "CRITICAL"
        elif pressure > 50 or open_incidents > 10:
            zone = "ELEVATED"
        else:
            zone = "STABLE"

        signals = []
        if pressure > 50:
            signals.append("elevated pressure")
        if sla_breaches > 0:
            signals.append("active sla breaches")
        if not health.get("ready", False):
            signals.append("runtime not ready")
        if ml["anomaly"]["score"] >= 0.5:
            signals.append("ml anomaly score elevated")

        context = {
            "environment": settings.APP_ENV,
            "tenant_id": self.tenant_id,
            "tenant_config": tenant_config,
            "zone": zone,
            "pressure": pressure,
            "chaos_score": chaos_score,
            "instability": instability,
            "ml_anomaly_score": ml["anomaly"]["score"],
            "ml_anomaly_level": ml["anomaly"]["level"],
            "ml_forecast_trend": ml["forecast"]["trend"],
            "ml_forecast_peak": ml["forecast"]["peak"],
            "ml_forecast_next_pressure": next_forecast_pressure,
            "ml_forecast": ml["forecast"],
            "ml_policy_recommendations": ml["policy"]["recommendations"],
            "mlops_prediction": ml.get("mlops_prediction"),
            "total_open_incidents": open_incidents,
            "total_sla_breaches": sla_breaches,
            "worker_enabled": health.get("worker_enabled", False),
            "provider_ok": health.get("provider_ok", False),
            "ready": health.get("ready", False),
            "observability_context": observability.get("observability_context"),
            "observability_source": observability.get("observability_context", {}).get("source"),
            "observability_summary": observability.get("observability_context", {}).get("summary"),
            "live_pressure": observability.get("latest_pressure", 0.0),
            "live_chaos": observability.get("live_chaos", observability.get("chaos", 0.0)),
            "live_metrics": observability.get("live_metrics", {}),
            "signals": signals,
            "summary": summary.get("top_hotspot_server") or "No current hotspot",
            "runbook_hint": "Observe → Analyze → Decide → Validate → Execute → Learn",
        }
        if isinstance(overrides, dict):
            merged = dict(context)
            for key in ("analysis_id", "incident_id", "scenario_id", "workspace_id", "workflow_id", "zone", "summary"):
                value = overrides.get(key)
                if value not in (None, ""):
                    merged[key] = value
            override_signals = overrides.get("signals")
            if isinstance(override_signals, list):
                merged["signals"] = list(dict.fromkeys([*context.get("signals", []), *[str(item) for item in override_signals if item]]))
            if "pressure" in overrides and overrides["pressure"] is not None:
                merged["pressure"] = int(overrides["pressure"])
            if "chaos_score" in overrides and overrides["chaos_score"] is not None:
                merged["chaos_score"] = float(overrides["chaos_score"])
            if "instability" in overrides and overrides["instability"] is not None:
                merged["instability"] = float(overrides["instability"])
            if "observability_context" in overrides and overrides["observability_context"] is not None:
                merged["observability_context"] = dict(overrides["observability_context"])
            if "retrieved_memories" in overrides and isinstance(overrides["retrieved_memories"], list):
                merged["retrieved_memories"] = [dict(item) for item in overrides["retrieved_memories"] if isinstance(item, dict)]
            if "memory_query" in overrides and overrides["memory_query"] not in (None, ""):
                merged["memory_query"] = str(overrides["memory_query"])
            return merged
        return context

    def _approval_payload(self, row: AutonomyApprovalRequest) -> dict:
        return {
            "id": str(row.id),
            "action": row.action,
            "risk": row.risk,
            "status": row.status,
            "reason": row.reason,
            "decided_by": row.decided_by,
            "decision_note": row.decision_note,
            "created_at": row.created_at.isoformat(),
            "decided_at": row.decided_at.isoformat() if row.decided_at else None,
            "context": row.context,
        }

    def _event_payload(self, row: AutonomyActionEvent) -> dict:
        return {
            "id": str(row.id),
            "action": row.action,
            "risk": row.risk,
            "result_state": row.result_state,
            "policy_result": row.policy_result,
            "actor": row.actor,
            "created_at": row.created_at.isoformat(),
            "note": row.note,
            "details": row.details,
        }

    def _shadow_payload(self, row: AutonomyShadowDecision) -> dict:
        return {
            "id": str(row.id),
            "tenant_id": row.tenant_id,
            "incident_id": row.incident_id,
            "action": row.action,
            "decision_kind": row.decision_kind,
            "mode": row.mode,
            "status": row.status,
            "rank": row.rank,
            "score": float(row.score),
            "confidence": float(row.confidence),
            "policy_result": row.policy_result,
            "approval_required": bool(row.approval_required),
            "advisory_only": bool(row.advisory_only),
            "reason": row.reason,
            "context": row.context,
            "decision": row.decision,
            "created_at": row.created_at.isoformat(),
        }

    def _record_shadow_decisions(self, state: dict, *, decision_kind: str) -> list[dict]:
        context = state.get("context") or {}
        incident_id = str(context.get("incident_id") or "")
        if not incident_id:
            return []
        recorded: list[dict] = []
        for decision in state.get("decisions", []):
            row = self.repo.create_shadow_decision(
                AutonomyShadowDecision(
                    tenant_id=self.tenant_id,
                    incident_id=incident_id,
                    action=str(decision.get("action") or ""),
                    decision_kind=decision_kind,
                    mode="shadow",
                    status=str(decision.get("status") or "blocked"),
                    rank=int(decision.get("rank") or 0),
                    score=float(decision.get("score") or 0.0),
                    confidence=float(decision.get("score") or 0.0),
                    policy_result=str(decision.get("policy_result") or ""),
                    approval_required=bool(decision.get("status") == "requires_approval"),
                    advisory_only=bool(decision.get("status") != "approved"),
                    reason=str(decision.get("reason") or ""),
                    context=context,
                    decision=decision,
                )
            )
            recorded.append(self._shadow_payload(row))
        return recorded

    def _ensure_pending_approval(self, action: str, context: dict) -> AutonomyApprovalRequest:
        existing = (
            self.db.query(AutonomyApprovalRequest)
            .filter(AutonomyApprovalRequest.action == action)
            .filter(AutonomyApprovalRequest.status == "pending")
            .filter(AutonomyApprovalRequest.tenant_id == self.tenant_id)
            .order_by(AutonomyApprovalRequest.created_at.desc())
            .first()
        )
        if existing is not None:
            return existing

        action_meta = self.policy_gateway.build_spec(action=action)
        return self.repo.create_approval(
            AutonomyApprovalRequest(
                tenant_id=self.tenant_id,
                action=action,
                risk=action_meta.risk,
                context=context,
                status="pending",
                reason=f"{action} requires approval based on current system state.",
            )
        )

    def evaluate_decisions(self, context_override: dict | None = None, *, persist_shadow: bool = True, decision_kind: str = "preview") -> dict:
        context = self.build_context(context_override)
        preview = build_decision_preview(context, policy_gateway=self.policy_gateway)
        decisions = preview["decisions"]
        pending_approvals = []

        for item in decisions:
            action = item["action"]
            allowed_actions = set(context.get("tenant_config", {}).get("allowed_actions", []))
            if allowed_actions and action not in allowed_actions:
                item["policy_override"] = "TENANT_BLOCKED"
                item["status"] = "blocked"
                item["reason"] = self._decision_reason(action, context, False)
                continue
            if item["status"] == "requires_approval":
                approval = self._ensure_pending_approval(action, context)
                pending_approvals.append(self._approval_payload(approval))

        summary = list(preview["summary"])
        summary[2] = f"{len(pending_approvals)} action(s) require approval."
        summary[3] = f"{len([item for item in decisions if item['status'] == 'blocked'])} action(s) were blocked by policy."
        shadow_decisions = self._record_shadow_decisions(
            {
                "context": context,
                "decisions": decisions,
            },
            decision_kind=decision_kind,
        ) if persist_shadow else []

        return {
            "context": context,
            "decisions": decisions,
            "pending_approvals": pending_approvals,
            "summary": summary,
            "shadow_decisions": shadow_decisions,
        }

    def preview_decision(self, context_override: dict | None = None) -> dict:
        return self.evaluate_decisions(context_override, persist_shadow=True, decision_kind="preview")

    def _decision_reason(self, action: str, context: dict, policy_result) -> str:
        return self.policy_gateway._reason(action=action, policy_result=policy_result, context=context)

    def _record_event(self, *, action: str, context: dict, policy_result: str | None, result_state: str, actor: str | None, outcome: dict, note: str | None = None) -> dict:
        action_meta = ACTIONS[action]
        feedback = build_feedback_record(action=action, policy_result=policy_result, outcome=outcome, context=context)
        row = self.repo.create_action_event(
            AutonomyActionEvent(
                tenant_id=self.tenant_id,
                action=action,
                risk=action_meta["risk"],
                result_state=result_state,
                policy_result=policy_result,
                actor=actor,
                context=context,
                details={
                    "outcome": outcome,
                    "feedback": feedback,
                },
                note=note,
            )
        )
        return self._event_payload(row)

    def run_cycle(self, actor: str | None = "system", context_override: dict | None = None) -> dict:
        state = self.evaluate_decisions(context_override=context_override, persist_shadow=True, decision_kind="cycle")
        context = state["context"]
        executed = []
        approvals = []
        blocked = []

        for decision in state["decisions"]:
            action = decision["action"]
            policy_result = decision["policy_result"]
            envelope = self.policy_gateway.build_envelope(action=action, context=context)
            if policy_result == "ALLOW":
                outcome = execute(action, context, db=self.db, envelope=envelope)
                executed.append(
                    self._record_event(
                        action=action,
                        context=context,
                        policy_result="ALLOW",
                        result_state="executed",
                        actor=actor,
                        outcome=outcome,
                        note="Executed from autonomy cycle.",
                    )
                )
            elif policy_result == "REQUIRES_APPROVAL":
                approval = self._ensure_pending_approval(action, context)
                approvals.append(self._approval_payload(approval))
                self._record_event(
                    action=action,
                    context=context,
                    policy_result="REQUIRES_APPROVAL",
                    result_state="pending_approval",
                    actor=actor,
                    outcome={"success": True, "approval_id": str(approval.id)},
                    note="Queued for human approval.",
                )
            else:
                blocked.append(
                    self._record_event(
                        action=action,
                        context=context,
                        policy_result="BLOCKED",
                        result_state="blocked",
                        actor=actor,
                        outcome={"success": False, "reason": "policy blocked"},
                        note="Action blocked by policy.",
                    )
                )

        return {
            **state,
            "executed": executed,
            "blocked": blocked,
            "summary": state["summary"] + [f"{len(executed)} action(s) executed."],
        }

    def get_shadow_status(self, limit: int = 50) -> dict:
        decisions = self.repo.list_shadow_decisions(limit=limit)
        total = len(decisions)
        approved = len([item for item in decisions if item.status == "approved"])
        requires_approval = len([item for item in decisions if item.status == "requires_approval"])
        blocked = len([item for item in decisions if item.status == "blocked"])
        advisory = len([item for item in decisions if item.advisory_only])
        average_confidence = round(sum(float(item.confidence or 0.0) for item in decisions) / total, 4) if total else 0.0
        approval_rate = round(approved / total, 4) if total else 0.0
        block_rate = round(blocked / total, 4) if total else 0.0
        advisory_rate = round(advisory / total, 4) if total else 0.0
        release_gate_ready = total >= 10 and approval_rate >= 0.6 and block_rate <= 0.2 and average_confidence >= 0.5
        if not total:
            gate_status = "not_enough_data"
            gate_reason = "No shadow decisions recorded yet."
        elif release_gate_ready:
            gate_status = "ready"
            gate_reason = "Shadow-mode KPIs meet the minimum acceptance thresholds."
        else:
            gate_status = "monitoring"
            gate_reason = "Shadow-mode KPIs do not yet meet the release gate."

        return {
            "shadow_mode": True,
            "window_days": 30,
            "decision_count": total,
            "approved_count": approved,
            "requires_approval_count": requires_approval,
            "blocked_count": blocked,
            "average_confidence": average_confidence,
            "approval_rate": approval_rate,
            "block_rate": block_rate,
            "advisory_rate": advisory_rate,
            "release_gate_ready": release_gate_ready,
            "gate_status": gate_status,
            "gate_reason": gate_reason,
            "thresholds": {
                "min_decisions": 10,
                "min_approval_rate": 0.6,
                "max_block_rate": 0.2,
                "min_confidence": 0.5,
            },
            "recent_decisions": [self._shadow_payload(item) for item in decisions],
        }

    def approve(self, approval_id: uuid.UUID, actor: str | None, note: str | None) -> dict | None:
        approval = self.repo.get_approval(approval_id)
        if approval is None:
            return None

        approval.status = "approved"
        approval.decided_by = actor
        approval.decision_note = note
        approval.decided_at = datetime.now(timezone.utc)
        self.repo.save_approval(approval)

        context = approval.context if isinstance(approval.context, dict) else {}
        workflow_id = context.get("workflow_id")
        if workflow_id and temporal_ready():
            signal_workflow_sync(
                str(workflow_id),
                "approve",
                {"approved": True, "actor": actor, "note": note},
            )

        outcome = execute(
            approval.action,
            context,
            db=self.db,
            envelope=self.policy_gateway.build_envelope(
                action=approval.action,
                context=context,
                approved=True,
                actor=actor,
            ),
        )
        self._record_event(
            action=approval.action,
            context=context,
            policy_result="REQUIRES_APPROVAL",
            result_state="executed_after_approval",
            actor=actor,
            outcome=outcome,
            note=note or "Approved and executed.",
        )
        return self.evaluate_decisions()

    def reject(self, approval_id: uuid.UUID, actor: str | None, note: str | None) -> dict | None:
        approval = self.repo.get_approval(approval_id)
        if approval is None:
            return None

        approval.status = "rejected"
        approval.decided_by = actor
        approval.decision_note = note
        approval.decided_at = datetime.now(timezone.utc)
        self.repo.save_approval(approval)

        context = approval.context if isinstance(approval.context, dict) else {}
        workflow_id = context.get("workflow_id")
        if workflow_id and temporal_ready():
            signal_workflow_sync(
                str(workflow_id),
                "reject",
                {"approved": False, "actor": actor, "note": note},
            )
        self._record_event(
            action=approval.action,
            context=context,
            policy_result="REQUIRES_APPROVAL",
            result_state="rejected",
            actor=actor,
            outcome={"success": False, "reason": "human rejected"},
            note=note or "Rejected by operator.",
        )
        return self.evaluate_decisions()

    def get_history(self, limit: int = 50) -> dict:
        approvals = self.repo.list_recent_approvals(limit=limit)
        events = self.repo.list_action_events(limit=limit)
        return {
            "approvals": [self._approval_payload(item) for item in approvals],
            "events": [self._event_payload(item) for item in events],
        }

    def list_pending_approvals(self) -> list[dict]:
        approvals = self.repo.list_pending_approvals()
        return [self._approval_payload(item) for item in approvals]
