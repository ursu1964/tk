from __future__ import annotations

from sqlalchemy.orm import Session

from app.services.autonomy_service import AutonomyService
from app.services.deployment_rehearsal_service import DeploymentRehearsalService
from app.services.runtime_health_service import RuntimeHealthService


class PromotionGateService:
    def __init__(self, db: Session) -> None:
        self.runtime = RuntimeHealthService(db)
        self.rehearsal = DeploymentRehearsalService()
        self.autonomy = AutonomyService(db)

    @staticmethod
    def _check(label: str, ready: bool) -> str:
        return f"{label}: {'ready' if ready else 'not_ready'}"

    def get_promotion_gate(self) -> dict:
        deployment_readiness = self.runtime.get_deployment_readiness()
        observability = self.runtime.get_observability_verification()
        production_verification = self.runtime.get_production_verification()
        live_rollout_proof = self.rehearsal.get_live_rollout_proof()
        shadow_status = self.autonomy.get_shadow_status()

        deployment_ready = deployment_readiness.get("release_gate_decision") == "ALLOW"
        observability_ready = bool(observability.get("ready"))
        production_ready = bool(production_verification.get("ready"))
        rollout_ready = bool(live_rollout_proof.get("ready"))
        shadow_ready = bool(shadow_status.get("release_gate_ready"))

        ready = all([deployment_ready, observability_ready, production_ready, rollout_ready, shadow_ready])
        blocking_checks = [
            check
            for check in [
                self._check("deployment readiness", deployment_ready),
                self._check("observability verification", observability_ready),
                self._check("production verification", production_ready),
                self._check("live rollout proof", rollout_ready),
                self._check("shadow mode gate", shadow_ready),
            ]
            if check.endswith("not_ready")
        ]

        return {
            "overall_status": "ready" if ready else "not_ready",
            "ready": ready,
            "release_gate_decision": "ALLOW" if ready else "BLOCK",
            "promotion_boundary": "deployment -> observability -> production verification -> rollout proof -> shadow gate",
            "deployment_readiness": deployment_readiness,
            "observability": observability,
            "production_verification": production_verification,
            "live_rollout_proof": live_rollout_proof,
            "shadow_status": shadow_status,
            "checks": [
                self._check("deployment readiness", deployment_ready),
                self._check("observability verification", observability_ready),
                self._check("production verification", production_ready),
                self._check("live rollout proof", rollout_ready),
                self._check("shadow mode gate", shadow_ready),
            ],
            "blocking_checks": blocking_checks,
            "release_gate_ready": ready,
        }
