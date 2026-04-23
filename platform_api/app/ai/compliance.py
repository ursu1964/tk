from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from sqlalchemy import text


POLICY_RULES: list[dict[str, str]] = [
    {
        "id": "prod_p1_human_approval",
        "condition": "priority == P1 and environment == prod",
        "action": "require_human_approval",
        "severity": "high",
        "enforcement_mode": "mandatory",
    },
    {
        "id": "high_risk_block",
        "condition": "risk == high",
        "action": "block",
        "severity": "high",
        "enforcement_mode": "mandatory",
    },
]


def hash_payload(payload: dict[str, Any]) -> str:
    normalized = json.dumps(payload, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(normalized).hexdigest()


def evaluate_policy_rules(context: dict[str, Any], action: str) -> dict[str, Any]:
    environment = str(context.get("environment", "dev"))
    priority = str(context.get("priority", 3))
    risk = str(context.get("risk", "low")).lower()
    applied: list[dict[str, str]] = []

    if environment == "prod" and priority in {"1", "P1"}:
        applied.append(POLICY_RULES[0])
        return {
            "decision": "require_approval",
            "policy_id": POLICY_RULES[0]["id"],
            "severity": POLICY_RULES[0]["severity"],
            "enforcement_mode": POLICY_RULES[0]["enforcement_mode"],
            "applied_rules": applied,
            "reason": f"{action} requires human approval in production for P1 incidents.",
        }

    if risk == "high":
        applied.append(POLICY_RULES[1])
        return {
            "decision": "blocked",
            "policy_id": POLICY_RULES[1]["id"],
            "severity": POLICY_RULES[1]["severity"],
            "enforcement_mode": POLICY_RULES[1]["enforcement_mode"],
            "applied_rules": applied,
            "reason": f"{action} is blocked because the current risk is high.",
        }

    return {
        "decision": "allow",
        "policy_id": "default_allow",
        "severity": "low",
        "enforcement_mode": "advisory",
        "applied_rules": applied,
        "reason": f"{action} is allowed under the current guardrails.",
    }


def build_audit_record(
    *,
    incident_id: str,
    action: str,
    alternatives: list[str],
    confidence: float,
    context: dict[str, Any],
    policy: dict[str, Any],
    chosen_action: str,
    model: str = "RL+Swarm",
    trace_id: str | None = None,
    correlation_id: str | None = None,
) -> dict[str, Any]:
    audit_event_id = str(uuid4())
    timestamp = datetime.now(timezone.utc)
    input_payload = {
        "incident_id": incident_id,
        "context": context,
        "alternatives": alternatives,
    }
    output_payload = {
        "chosen_action": chosen_action,
        "confidence": confidence,
        "policy": policy,
    }
    return {
        "event_id": audit_event_id,
        "timestamp": timestamp,
        "timestamp_iso": timestamp.isoformat(),
        "actor": "cognitive.pipeline",
        "action": action,
        "target": incident_id,
        "input_hash": hash_payload(input_payload),
        "output_hash": hash_payload(output_payload),
        "correlation_id": correlation_id or str(context.get("correlation_id") or ""),
        "trace_id": trace_id or str(context.get("trace_id") or ""),
        "model": model,
        "inputs": input_payload,
        "output": output_payload,
    }


def persist_audit_record(db, *, audit_record: dict[str, Any]) -> dict[str, Any]:
    if db is None:
        return {"status": "skipped", "audit_record": audit_record}

    details = json.dumps(audit_record, sort_keys=True, default=str)
    db.execute(
        text(
            """
            INSERT INTO audit_logs (
                id,
                action,
                entity_type,
                status,
                source,
                details,
                parsed_rows,
                imported_rows,
                skipped_rows,
                created_at
            )
            VALUES (
                :id,
                :action,
                :entity_type,
                :status,
                :source,
                :details,
                :parsed_rows,
                :imported_rows,
                :skipped_rows,
                :created_at
            )
            """
        ),
        {
            "id": audit_record["event_id"],
            "action": audit_record["action"],
            "entity_type": audit_record["target"],
            "status": audit_record.get("output", {}).get("policy", {}).get("decision", "success"),
            "source": audit_record["actor"],
            "details": details,
            "parsed_rows": 0,
            "imported_rows": 0,
            "skipped_rows": 0,
            "created_at": audit_record["timestamp"],
        },
    )
    db.commit()
    return {"status": "recorded", "audit_record": audit_record}
