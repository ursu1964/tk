from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.compliance import build_audit_record, persist_audit_record
from app.control import collect_metrics, compute_reward, execute_action, rollback_action, run_canary, safety_check, verify
from app.digital_twin.integration import validate_decision
from app.events.catalog import validate_event_type
from app.runtime.events.emitter import emit_runtime_event

if TYPE_CHECKING:
    from app.models.control_action import ControlAction


class _DecisionServiceProxy:
    def __init__(self, db: Session) -> None:
        self.db = db
        self._service = None

    def _resolve(self):
        if self._service is None:
            from app.services.decision_service import DecisionService

            self._service = DecisionService(self.db)
        return self._service

    def __getattr__(self, item: str):
        return getattr(self._resolve(), item)


class _IncidentDetailServiceProxy:
    def __init__(self, db: Session) -> None:
        self.db = db
        self._service = None

    def _resolve(self):
        if self._service is None:
            from app.services.incident_detail_service import IncidentDetailService

            self._service = IncidentDetailService(self.db)
        return self._service

    def __getattr__(self, item: str):
        return getattr(self._resolve(), item)


class ControlService:
    def __init__(self, db: Session, tenant_id: str | None = None) -> None:
        self.db = db
        self.tenant_id = tenant_id or "default"
        self.decision_service = _DecisionServiceProxy(db)
        self.incident_detail_service = _IncidentDetailServiceProxy(db)

    def _latest(self, incident_id: str) -> ControlAction | None:
        stmt = (
            select(ControlAction)
            .where(ControlAction.incident_id == incident_id, ControlAction.tenant_id == self.tenant_id)
            .order_by(ControlAction.created_at.desc())
        )
        return self.db.execute(stmt).scalars().first()

    def _serialize(self, row: ControlAction | None) -> dict | None:
        if row is None:
            return None
        return {
            "id": str(row.id),
            "tenant_id": row.tenant_id,
            "incident_id": row.incident_id,
            "action": row.action,
            "mode": row.mode,
            "canary_passed": row.canary_passed,
            "rollback_triggered": row.rollback_triggered,
            "status": row.status,
            "reward": float(row.reward),
            "decision": dict(row.decision or {}),
            "verification": dict(row.verification or {}),
            "result": dict(row.result or {}),
            "created_at": row.created_at.isoformat(),
        }

    def history(self, incident_id: str, limit: int = 20) -> list[dict]:
        stmt = (
            select(ControlAction)
            .where(ControlAction.incident_id == incident_id, ControlAction.tenant_id == self.tenant_id)
            .order_by(ControlAction.created_at.desc())
            .limit(limit)
        )
        rows = self.db.execute(stmt).scalars().all()
        return [self._serialize(row) for row in rows]

    def status(self, incident_id: str) -> dict:
        return {
            "incident_id": incident_id,
            "latest": self._serialize(self._latest(incident_id)),
            "history": self.history(incident_id, limit=10),
        }

    def execute(self, payload: dict) -> dict:
        incident_id = str(payload.get("incident_id") or "")
        if not incident_id:
            raise ValueError("incident_id is required")

        tenant_id = str(payload.get("tenant_id") or self.tenant_id or "default")
        action_override = str(payload.get("action") or "").strip() or None
        detail = self.incident_detail_service.get_incident_detail(uuid.UUID(incident_id), tenant_id=tenant_id)
        decision_payload = self.decision_service.get_decision(uuid.UUID(incident_id), tenant_id=tenant_id)
        context = dict(decision_payload.get("execution_context") or {})
        context.update(payload.get("context") or {})
        context.setdefault("incident_id", incident_id)
        context.setdefault("tenant_id", tenant_id)
        action = action_override or str(decision_payload.get("recommended_action") or "restart_service")
        decision = {
            "action": action,
            "confidence": float(decision_payload.get("confidence", 0.0) or 0.0),
            "policy": decision_payload.get("policy") or {},
            "approval_required": bool(decision_payload.get("approval_required", False)),
            "advisory_only": bool(decision_payload.get("advisory_only", True)),
        }

        safety = safety_check(context, decision)
        if not safety["allowed"]:
            row = self._persist_action(
                incident_id=incident_id,
                action=action,
                mode=safety["mode"],
                canary_passed=False,
                rollback_triggered=False,
                status="manual_required",
                reward=0.0,
                decision=decision,
                verification={"status": "manual_required", "reason": safety["reason"]},
                result={"status": "manual_required", "reason": safety["reason"]},
                context=context,
            )
            self._emit("ControlActionPendingApproval", incident_id=incident_id, decision=decision, context=context, result=row)
            return row

        twin_validation = validate_decision(context, decision)
        if not twin_validation["approved"]:
            row = self._persist_action(
                incident_id=incident_id,
                action=action,
                mode="twin",
                canary_passed=False,
                rollback_triggered=False,
                status="twin_rejected",
                reward=-10.0,
                decision=decision,
                verification={
                    "status": "failed",
                    "reason": twin_validation["reason"],
                    "twin": twin_validation,
                },
                result={
                    "status": "twin_rejected",
                    "reason": twin_validation["reason"],
                    "twin": twin_validation,
                },
                context=context,
            )
            self._emit("ControlActionRejected", incident_id=incident_id, decision=decision, context=context, result=row)
            return row

        canary = run_canary(action, context, decision)
        if not canary["approved"]:
            row = self._persist_action(
                incident_id=incident_id,
                action=action,
                mode="canary",
                canary_passed=False,
                rollback_triggered=False,
                status="rejected_canary",
                reward=-5.0,
                decision=decision,
                verification={"status": "failed", "reason": canary["message"], "error_rate": canary["error_rate"]},
                result=canary,
                context=context,
            )
            self._emit("ControlActionRejected", incident_id=incident_id, decision=decision, context=context, result=row)
            return row

        before = collect_metrics(context, action=action, phase="before")
        execution_result = execute_action(action, context)
        after = collect_metrics(context, action=action, phase="after", execution_result=execution_result)
        verification = verify(context, after)
        rollback_result = None
        rollback_triggered = False
        final_result = dict(execution_result)
        final_status = str(execution_result.get("status") or "unknown")
        if verification["status"] != "success":
            rollback_result = rollback_action(action, context, execution_result=execution_result)
            rollback_triggered = True
            final_result = {
                **execution_result,
                "rollback": rollback_result,
            }
            if rollback_result.get("success"):
                final_status = "rolled_back"
            else:
                final_status = "degraded"

        reward = compute_reward(before, after)
        row = self._persist_action(
            incident_id=incident_id,
            action=action,
            mode=safety["mode"],
            canary_passed=True,
            rollback_triggered=rollback_triggered,
            status=final_status,
            reward=reward,
            decision=decision,
            verification={
                **verification,
                "before": before,
                "after": after,
                "canary": canary,
                "rollback": rollback_result,
            },
            result=final_result,
            context=context,
        )
        if rollback_triggered:
            self._emit(
                "ControlActionRolledBack",
                incident_id=incident_id,
                decision=decision,
                context=context,
                result=row,
                extras={
                    "rollback": rollback_result,
                    "verification_status": verification.get("status"),
                },
            )
        self._emit(
            "ControlActionCompleted",
            incident_id=incident_id,
            decision=decision,
            context=context,
            result=row,
            extras={
                "mode": safety["mode"],
                "canary_passed": True,
                "rollback_triggered": rollback_triggered,
            },
        )
        return row

    def _persist_action(
        self,
        *,
        incident_id: str,
        action: str,
        mode: str,
        canary_passed: bool,
        rollback_triggered: bool,
        status: str,
        reward: float,
        decision: dict,
        verification: dict,
        result: dict,
        context: dict,
    ) -> dict:
        from app.models.control_action import ControlAction

        row = ControlAction(
            tenant_id=self.tenant_id,
            incident_id=incident_id,
            action=action,
            mode=mode,
            canary_passed=canary_passed,
            rollback_triggered=rollback_triggered,
            status=status,
            reward=reward,
            decision=decision,
            verification=verification,
            result=result,
        )
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        try:
            audit_record = build_audit_record(
                incident_id=incident_id,
                action=action,
                alternatives=list((decision.get("alternatives") or [])),
                confidence=float(decision.get("confidence", 0.0) or 0.0),
                context=context,
                policy=decision.get("policy") or {},
                chosen_action=action,
                model="control+policy+twin",
                trace_id=str(context.get("trace_id") or ""),
                correlation_id=str(context.get("correlation_id") or incident_id),
            )
            persist_audit_record(self.db, audit_record=audit_record)
        except Exception:
            pass
        return self._serialize(row)

    def _emit(self, event_type: str, *, incident_id: str, decision: dict, context: dict, result: dict, extras: dict | None = None) -> None:
        try:
            validate_event_type(event_type)
            emit_runtime_event(
                self.db,
                event_type=event_type,
                environment=str(context.get("environment") or "dev"),
                anchors={
                    "incident_id": incident_id,
                    "correlation_id": str(context.get("correlation_id") or incident_id),
                },
                status="success",
                metadata={
                    "tenant_id": self.tenant_id,
                    "action": decision.get("action"),
                    "status": result.get("status"),
                },
                data={
                    "incident_id": incident_id,
                    "action": decision.get("action"),
                    "status": result.get("status"),
                    "result": result,
                    **(extras or {}),
                },
                trace_context={
                    "trace_id": str(context.get("trace_id") or ""),
                    "correlation_id": str(context.get("correlation_id") or incident_id),
                },
            )
        except Exception:
            pass
