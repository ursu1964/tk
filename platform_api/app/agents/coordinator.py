from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.agent_heartbeat import AgentHeartbeat
from app.agents.core.message_bus import MessageBus
from app.agents.decision_agent import DecisionAgent
from app.agents.diagnosis_agent import DiagnosisAgent
from app.agents.execution_agent import ExecutionAgent
from app.agents.forecast_agent import ForecastAgent
from app.agents.observability_agent import ObservabilityAgent
from app.core.config import settings
from app.models.agent_memory import AgentMemory
from app.models.autonomy_approval_request import AutonomyApprovalRequest
from app.runtime.autonomy.action_registry import ACTIONS
from app.runtime.autonomy.policy_engine import evaluate_policy
from app.services.mlops_service import MlopsService


AGENT_PROFILES = [
    {
        "role": "architect",
        "agent": "decision_agent",
        "responsibility": "turn signals into a decision plan",
        "talks_to": ["programmer", "debugger"],
        "receives_from": ["analyst", "forecaster", "debugger"],
    },
    {
        "role": "programmer",
        "agent": "execution_agent",
        "responsibility": "execute approved actions and record outcomes",
        "talks_to": ["debugger", "analyst"],
        "receives_from": ["architect"],
    },
    {
        "role": "debugger",
        "agent": "diagnosis_agent",
        "responsibility": "inspect failures and isolate likely causes",
        "talks_to": ["architect", "programmer"],
        "receives_from": ["programmer"],
    },
    {
        "role": "analyst",
        "agent": "observability_agent",
        "responsibility": "measure pressure, anomaly, and chaos",
        "talks_to": ["architect", "forecaster"],
        "receives_from": ["agents.run", "runtime"],
    },
    {
        "role": "forecaster",
        "agent": "forecast_agent",
        "responsibility": "predict near-term pressure and risk",
        "talks_to": ["architect"],
        "receives_from": ["analyst"],
    },
]


class Coordinator:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.bus = MessageBus(db)
        self.observability = ObservabilityAgent()
        self.diagnosis = DiagnosisAgent()
        self.forecast = ForecastAgent(MlopsService(db))
        self.decision = DecisionAgent()
        self.execution = ExecutionAgent()

    def _store_memory(self, context_type: str, data: dict) -> None:
        row = AgentMemory(context_type=context_type, data=data)
        self.db.add(row)
        self.db.commit()

    def _pulse_heartbeat(self, *, role: str, agent: str, status: str = "active", message_type: str | None = None, note: str | None = None, anchors: dict | None = None) -> None:
        row = AgentHeartbeat(
            role=role,
            agent=agent,
            status=status,
            message_type=message_type,
            note=note,
            anchors=anchors or {},
        )
        self.db.add(row)
        self.db.commit()

    def _resolve_conflict(self, observability: dict, forecast: dict, diagnosis: dict) -> dict:
        confidence = (
            0.4 * float(observability.get("chaos", 0.0))
            + 0.3 * float(forecast.get("confidence", 0.5) if isinstance(forecast, dict) else 0.5)
            + 0.3 * min(1.0, len(diagnosis.get("affected_services", [])) / 5.0)
        )
        if float(observability.get("chaos", 0.0)) > 0.75:
            forecast = {**forecast, "prediction": max(float(forecast.get("prediction", 0) or 0), float(observability.get("pressure", 0) or 0))}
        return {
            "confidence": round(confidence, 2),
            "forecast": forecast,
            "priority": "Policy > Decision > Forecast > Observability",
        }

    @staticmethod
    def _extract_anchors(payload: dict) -> dict:
        if not isinstance(payload, dict):
            return {}
        anchors = {}
        for key in ("analysis_id", "scenario_id", "workspace_id", "job_id", "incident_id", "correlation_id"):
            value = payload.get(key)
            if value:
                anchors[key] = str(value)
        nested = payload.get("anchors")
        if isinstance(nested, dict):
            for key in ("analysis_id", "scenario_id", "workspace_id", "job_id", "incident_id", "correlation_id"):
                value = nested.get(key)
                if value and key not in anchors:
                    anchors[key] = str(value)
        return anchors

    def handle_event(self, event: dict) -> dict:
        payload = event.get("payload", {})
        anchors = self._extract_anchors(payload)
        metrics = payload.get("metrics", payload)

        self._pulse_heartbeat(
            role="analyst",
            agent="observability_agent",
            message_type=event.get("type"),
            note="measured input signals",
            anchors=anchors,
        )
        observability = self.observability.analyze(metrics)
        self._pulse_heartbeat(
            role="debugger",
            agent="diagnosis_agent",
            message_type=event.get("type"),
            note="diagnosed affected services",
            anchors=anchors,
        )
        diagnosis = self.diagnosis.diagnose({"signals": payload.get("signals", []), "zone": payload.get("zone", "STABLE")})
        self._pulse_heartbeat(
            role="forecaster",
            agent="forecast_agent",
            message_type=event.get("type"),
            note="generated forecast",
            anchors=anchors,
        )
        forecast = self.forecast.forecast({"pressure": observability["pressure"], "chaos_score": observability["chaos"], "environment": settings.APP_ENV})
        self._pulse_heartbeat(
            role="architect",
            agent="decision_agent",
            message_type=event.get("type"),
            note="resolved decision priority",
            anchors=anchors,
        )
        resolution = self._resolve_conflict(observability, forecast, diagnosis)
        decisions = self.decision.decide_actions(observability, diagnosis, resolution["forecast"])

        approved = []
        pending = []
        blocked = []
        executed = []

        self.bus.publish(
            source="observability_agent",
            target="coordinator",
            message_type="ANOMALY_DETECTED",
            payload={"observability": observability, "diagnosis": diagnosis, "forecast": resolution["forecast"]},
        )
        self._store_memory("incident_context", {"event": event, "observability": observability, "diagnosis": diagnosis, "forecast": forecast})

        for action in decisions:
            policy = evaluate_policy(action, {"environment": settings.APP_ENV, "pressure": observability["pressure"], "chaos_score": observability["chaos"]})
            if policy is True:
                self._pulse_heartbeat(
                    role="programmer",
                    agent="execution_agent",
                    message_type=event.get("type"),
                    note=f"executed {action}",
                    anchors=anchors,
                )
                outcome = self.execution.execute_action(action, {**payload, "observability": observability, "diagnosis": diagnosis, "forecast": forecast, "_db": self.db})
                approved.append(action)
                executed.append(outcome)
                self.bus.publish(source="execution_agent", target="coordinator", message_type="ACTION_EXECUTED", payload={"action": action, "outcome": outcome})
            elif policy == "REQUIRES_APPROVAL":
                approval = AutonomyApprovalRequest(
                    action=action,
                    risk=ACTIONS[action]["risk"],
                    context={"observability": observability, "diagnosis": diagnosis, "forecast": forecast},
                    status="pending",
                    reason=f"{action} requires approval in multi-agent coordination.",
                )
                self.db.add(approval)
                self.db.commit()
                pending.append({"id": str(approval.id), "action": action, "risk": ACTIONS[action]["risk"], "status": approval.status})
                self.bus.publish(source="decision_agent", target="policy", message_type="APPROVAL_REQUIRED", payload={"action": action, "approval_id": str(approval.id)})
            else:
                blocked.append(action)
                self.bus.publish(source="decision_agent", target="policy", message_type="ACTION_BLOCKED", payload={"action": action})

        result = {
            "observability": observability,
            "diagnosis": diagnosis,
            "forecast": forecast,
            "resolution": resolution,
            "decisions": decisions,
            "approved": approved,
            "pending": pending,
            "blocked": blocked,
            "executed": executed,
        }
        self._store_memory("last_decision", result)
        return result

    def run(self) -> dict:
        return self.handle_event(
            {
                "type": "TICK",
                "source": "agents.run",
                "payload": {
                    "metrics": {
                        "pressure": 72,
                        "chaos_score": 0.82,
                    },
                    "zone": "CRITICAL",
                    "signals": ["synthetic tick"],
                },
            }
        )

    def ping(self) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        for profile in AGENT_PROFILES:
            self._pulse_heartbeat(
                role=profile["role"],
                agent=profile["agent"],
                status="active",
                message_type="HEARTBEAT_PING",
                note="manual heartbeat refresh",
                anchors={},
            )
        self._store_memory("heartbeat_ping", {"observed_at": now, "roles": [profile["role"] for profile in AGENT_PROFILES]})
        return self.get_dashboard()

    def get_dashboard(self) -> dict:
        messages = self.bus.list_messages(limit=50)
        heartbeats = (
            self.db.query(AgentHeartbeat)
            .order_by(AgentHeartbeat.observed_at.desc())
            .limit(50)
            .all()
        )
        now = datetime.now(timezone.utc)
        window_minutes = 5
        role_rows = []
        for profile in AGENT_PROFILES:
            heartbeat_rows = [row for row in heartbeats if row.agent == profile["agent"] or row.role == profile["role"]]
            latest_hb = heartbeat_rows[0] if heartbeat_rows else None
            latest_at = latest_hb.observed_at if latest_hb else None
            active = bool(latest_at and (now - latest_at).total_seconds() <= window_minutes * 60 and (latest_hb.status or "") != "offline")
            active_messages = [row for row in messages if row.source == profile["agent"] or row.target == profile["agent"]]
            latest_row = sorted(active_messages, key=lambda row: row.created_at, reverse=True)[0] if active_messages else None
            anchors = self._extract_anchors((latest_hb.anchors if latest_hb else {}) or (latest_row.payload if latest_row else {}))
            role_rows.append(
                {
                    "role": profile["role"],
                    "agent": profile["agent"],
                    "responsibility": profile["responsibility"],
                    "talks_to": profile["talks_to"],
                    "receives_from": profile["receives_from"],
                    "status": "active" if active else ("idle" if heartbeat_rows or active_messages else "offline"),
                    "message_count": len(active_messages),
                    "last_message_type": latest_row.message_type if latest_row else None,
                    "last_message_at": latest_at.isoformat() if latest_at else None,
                    "speaking_now": latest_row.source if active and latest_row else None,
                    "heartbeat_status": latest_hb.status if latest_hb else "offline",
                    "heartbeat_at": latest_at.isoformat() if latest_at else None,
                    "heartbeat_note": latest_hb.note if latest_hb else None,
                    "anchors": anchors,
                }
            )

        active_agent_count = sum(1 for item in role_rows if item["status"] == "active")
        recent_speakers = [
            {
                "source": row.source,
                "target": row.target,
                "message_type": row.message_type,
                "status": row.status,
                "created_at": row.created_at.isoformat(),
                "anchors": self._extract_anchors(row.payload),
            }
            for row in messages[:5]
        ]

        return {
            "agents": role_rows,
            "active_agent_count": active_agent_count,
            "total_agent_count": len(role_rows),
            "speaking_now": recent_speakers[0] if recent_speakers else None,
            "heartbeats": [
                {
                    "id": str(row.id),
                    "role": row.role,
                    "agent": row.agent,
                    "status": row.status,
                    "message_type": row.message_type,
                    "note": row.note,
                    "anchors": row.anchors or {},
                    "observed_at": row.observed_at.isoformat(),
                }
                for row in heartbeats
            ],
            "analysis_links": sorted(
                {
                    str(value)
                    for row in messages
                    for value in self._extract_anchors(row.payload).values()
                }
            ),
            "messages": [
                {
                    "id": str(row.id),
                    "source": row.source,
                    "target": row.target,
                    "message_type": row.message_type,
                    "payload": row.payload,
                    "status": row.status,
                    "created_at": row.created_at.isoformat(),
                }
                for row in messages
            ],
            "memory": [
                {
                    "id": str(row.id),
                    "context_type": row.context_type,
                    "data": row.data,
                    "created_at": row.created_at.isoformat(),
                }
                for row in self.db.query(AgentMemory).order_by(AgentMemory.created_at.desc()).limit(50).all()
            ],
            "pending_approvals": [
                {
                    "id": str(item.id),
                    "action": item.action,
                    "risk": item.risk,
                    "status": item.status,
                    "reason": item.reason,
                    "created_at": item.created_at.isoformat(),
                }
                for item in self.db.query(AutonomyApprovalRequest).filter(AutonomyApprovalRequest.status == "pending").order_by(AutonomyApprovalRequest.created_at.desc()).limit(50).all()
            ],
        }

    def simulate(self, simulation_run: dict) -> dict:
        history = simulation_run.get("history", [])
        outputs = [self.handle_event({"payload": snapshot}) for snapshot in history]
        return {
            "simulation_id": simulation_run.get("id"),
            "outputs": outputs,
            "summary": {
                "steps": len(outputs),
                "executed": sum(len(item.get("executed", [])) for item in outputs),
                "pending": sum(len(item.get("pending", [])) for item in outputs),
                "blocked": sum(len(item.get("blocked", [])) for item in outputs),
            },
        }
