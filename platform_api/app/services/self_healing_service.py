from __future__ import annotations

from sqlalchemy.orm import Session

from app.services.autonomy_service import AutonomyService
from app.services.deployment_rehearsal_service import DeploymentRehearsalService
from app.services.promotion_gate_service import PromotionGateService
from app.services.runtime_health_service import RuntimeHealthService


class SelfHealingService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.runtime = RuntimeHealthService(db)
        self.promotion_gate = PromotionGateService(db)
        self.rehearsal = DeploymentRehearsalService()
        self._autonomy_service: AutonomyService | None = None

    def _get_autonomy_service(self) -> AutonomyService:
        if self._autonomy_service is None:
            self._autonomy_service = AutonomyService(self.db)
        return self._autonomy_service

    def _issue_for_state(self, promotion_gate: dict, observability: dict, runtime: dict, shadow: dict) -> dict:
        if not promotion_gate.get("ready", False):
            return {
                "type": "promotion_gate_failure",
                "severity": "critical",
                "affected_components": ["deployment", "observability", "shadow_mode"],
            }

        if not observability.get("ready", False):
            return {
                "type": "observability_gap",
                "severity": "high",
                "affected_components": ["prometheus", "grafana", "alerting"],
            }

        if not runtime.get("ready", False):
            return {
                "type": "runtime_degradation",
                "severity": "high",
                "affected_components": ["backend", "database", "provider", "worker"],
            }

        if not shadow.get("release_gate_ready", False):
            return {
                "type": "shadow_mode_not_ready",
                "severity": "medium",
                "affected_components": ["autonomy", "approval_flow"],
            }

        return {
            "type": "healthy",
            "severity": "low",
            "affected_components": [],
        }

    def _build_fix_proposal(self, issue: dict, promotion_gate: dict, observability: dict, runtime: dict) -> dict:
        if issue["type"] == "healthy":
            return {
                "status": "not_required",
                "target": "monitoring_only",
                "change_description": "No fix required; system is healthy.",
                "scope": "none",
                "expected_effect": "Maintain current healthy state.",
                "validation_mode": "live_monitoring",
            }

        if issue["type"] == "promotion_gate_failure":
            target = "promotion gate + rollout readiness"
            change_description = "Block promotion until deployment, observability, rollout proof, and shadow evidence all agree."
            scope = "release_governance"
        elif issue["type"] == "observability_gap":
            target = "prometheus/grafana/alert pipeline"
            change_description = "Restore live observability signals and confirm alert reachability."
            scope = "observability"
        elif issue["type"] == "runtime_degradation":
            target = "runtime readiness path"
            change_description = "Investigate runtime readiness, DB connectivity, provider health, and worker availability."
            scope = "runtime"
        else:
            target = "autonomy shadow gate"
            change_description = "Keep autonomy in shadow mode until thresholds are satisfied."
            scope = "autonomy_governance"

        validation_notes = []
        if promotion_gate.get("ready") is False:
            validation_notes.append("promotion gate remains BLOCK")
        if observability.get("ready") is False:
            validation_notes.append("observability is not ready")
        if runtime.get("ready") is False:
            validation_notes.append("runtime is not ready")

        return {
            "status": "proposed",
            "target": target,
            "change_description": change_description,
            "scope": scope,
            "expected_effect": "Reduce the identified operational risk without changing production behavior automatically.",
            "validation_mode": "safe_mode",
            "validation_notes": validation_notes,
            "approval_required": True,
            "apply_status": "pending_approval",
            "apply_restriction": "No production change is applied automatically.",
        }

    def get_self_healing_report(self) -> dict:
        deployment_readiness = self.runtime.get_deployment_readiness()
        observability = self.runtime.get_observability_verification()
        runtime = self.runtime.get_ready()
        promotion_gate = self.promotion_gate.get_promotion_gate()
        shadow = self._get_autonomy_service().get_shadow_status()
        rehearsal = self.rehearsal.get_live_rollout_proof()

        detected_issue = self._issue_for_state(
            promotion_gate=promotion_gate,
            observability=observability,
            runtime=runtime,
            shadow=shadow if isinstance(shadow, dict) else {},
        )
        fix_proposal = self._build_fix_proposal(detected_issue, promotion_gate, observability, runtime)

        findings = []
        evidence = []
        if detected_issue["type"] != "healthy":
            findings.extend([item for item in promotion_gate.get("blocking_checks", []) if item])
            findings.extend([item for item in observability.get("checks", []) if item])
            findings.extend([item for item in runtime.get("details", []) if item])
            evidence.extend(
                [
                    "/health/promotion-gate",
                    "/health/observability",
                    "/health/ready",
                    "/health/verification",
                    "/health/live-rollout",
                ]
            )
        else:
            findings.append("System is healthy; no remediation required.")

        rollback_ready = bool(rehearsal.get("rollback", {}).get("success") or rehearsal.get("rollback", {}).get("ready"))
        recommended_action = (
            "Block promotion and investigate failing gate checks"
            if detected_issue["type"] != "healthy"
            else "Continue monitoring"
        )

        workflow = [
            {
                "stage": "detect",
                "status": "complete",
                "evidence": "Live health, observability, promotion gate, rollout rehearsal, and shadow status were inspected.",
            },
            {
                "stage": "diagnose",
                "status": "complete",
                "evidence": detected_issue["type"],
            },
            {
                "stage": "propose",
                "status": "complete",
                "evidence": fix_proposal["status"],
            },
            {
                "stage": "validate",
                "status": "complete" if promotion_gate.get("ready") and observability.get("ready") and runtime.get("ready") else "partial",
                "evidence": promotion_gate.get("release_gate_decision", "BLOCK"),
            },
            {
                "stage": "approve",
                "status": "pending",
                "evidence": "human approval required before apply",
            },
            {
                "stage": "apply",
                "status": "blocked",
                "evidence": "self-healing service is read-only",
            },
            {
                "stage": "verify",
                "status": "pending_live_validation" if detected_issue["type"] != "healthy" else "complete",
                "evidence": "live environment verification required",
            },
            {
                "stage": "rollback",
                "status": "available" if rollback_ready else "not_available",
                "evidence": rehearsal.get("rollback", {}).get("message") or rehearsal.get("rollback", {}).get("status") or "n/a",
            },
        ]

        final_status = "RESOLVED"
        if detected_issue["type"] != "healthy":
            final_status = "PARTIAL" if rollback_ready else "FAILED"

        return {
            "overall_status": "healthy" if detected_issue["type"] == "healthy" else "needs_attention",
            "detected_issue": detected_issue,
            "fix_proposal": fix_proposal,
            "workflow": workflow,
            "root_cause_analysis": {
                "findings": findings,
                "evidence": evidence,
            },
            "action_taken": {
                "remediation_applied": "No automatic remediation executed; promotion gate remains blocked.",
                "components_affected": detected_issue["affected_components"],
            },
            "validation_results": {
                "health_checks": runtime.get("details", []),
                "observability": observability.get("checks", []),
                "promotion_gate_result": promotion_gate.get("release_gate_decision", "BLOCK"),
            },
            "rollback": {
                "executed": False,
                "reason": "self-healing service is read-only; rollback must be triggered by operator or release controller",
                "result": "not_executed",
                "available": rollback_ready,
            },
            "final_status": final_status,
            "evidence_log": {
                "artifacts": [
                    "promotion gate response",
                    "observability verification",
                    "deployment readiness",
                    "live rollout proof",
                    "shadow status",
                ],
                "report_location": "docs/reports/self-healing-log.md",
            },
            "recommendations": [
                recommended_action,
                "Execute rollback if live validation degrades",
                "Keep autonomy in shadow mode until thresholds are met",
            ],
        }
