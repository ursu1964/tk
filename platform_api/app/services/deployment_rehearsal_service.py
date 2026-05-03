from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from app.control import rollback_action, run_canary
from app.services.runtime_health_service import RuntimeHealthService


class DeploymentRehearsalService:
    def __init__(self) -> None:
        self.manifest_path = Path(__file__).resolve().parents[2] / "deploy" / "k8s" / "production-stack.yaml"
        self._observability_service = RuntimeHealthService(db=object())

    def _read_manifest(self) -> str:
        if not self.manifest_path.exists():
            return ""
        return self.manifest_path.read_text(encoding="utf-8")

    def _check_markers(self, manifest: str) -> tuple[list[str], list[str]]:
        required_patterns = {
            "namespace: ns-platform-core": "platform core namespace",
            "namespace: ns-runtime": "runtime namespace",
            "namespace: ns-agents": "agents namespace",
            "name: ns-simulation": "simulation namespace",
            "namespace: ns-data-layer": "data layer namespace",
            "namespace: ns-observability": "observability namespace",
            "name: platform-api": "platform api deployment/service",
            "name: runtime-worker": "runtime worker deployment",
            "name: predictive-worker": "predictive worker deployment",
            "name: analytics-worker": "analytics worker deployment",
            "readinessProbe": "readiness probe",
            "livenessProbe": "liveness probe",
            "PROMETHEUS_URL": "prometheus env wiring",
            "KUBERNETES_ENABLED": "kubernetes enabled flag",
            "KUBERNETES_NAMESPACE": "kubernetes namespace wiring",
            "POSTGRES_HOST": "postgres connectivity wiring",
            "rollingUpdate": "rolling update strategy",
        }

        checks: list[str] = []
        missing: list[str] = []
        for pattern, label in required_patterns.items():
            if pattern in manifest:
                checks.append(f"{label} present")
            else:
                missing.append(f"{label} missing")
        return checks, missing

    def _kubectl_dry_run(self) -> dict:
        kubectl = shutil.which("kubectl")
        if not kubectl:
            return {
                "available": False,
                "ready": False,
                "check": "kubectl unavailable",
                "output": "",
            }

        try:
            result = subprocess.run(
                [kubectl, "apply", "--dry-run=client", "-f", str(self.manifest_path)],
                check=True,
                capture_output=True,
                text=True,
            )
            return {
                "available": True,
                "ready": True,
                "check": "kubectl dry-run passed",
                "output": (result.stdout or "").strip(),
            }
        except subprocess.CalledProcessError as exc:
            output = "\n".join(part for part in [exc.stdout or "", exc.stderr or ""] if part).strip()
            return {
                "available": True,
                "ready": False,
                "check": "kubectl dry-run failed",
                "output": output,
            }

    def get_rehearsal(self) -> dict:
        manifest = self._read_manifest()
        manifest_missing = not manifest
        checks, missing = self._check_markers(manifest)
        kubectl_result = self._kubectl_dry_run()
        ready = not missing and kubectl_result["ready"]

        if not missing and not kubectl_result["available"]:
            ready = True

        if manifest_missing:
            missing.insert(0, f"manifest missing: {self.manifest_path}")
            ready = False

        return {
            "overall_status": "ready" if ready else "not_ready",
            "ready": ready,
            "manifest_path": str(self.manifest_path),
            "checks": checks + [kubectl_result["check"]],
            "missing_checks": missing,
            "kubectl": kubectl_result,
            "release_gate_ready": ready,
        }

    def get_rollout_rehearsal(self) -> dict:
        manifest = self._read_manifest()
        manifest_missing = not manifest
        checks, missing = self._check_markers(manifest)
        kubectl_result = self._kubectl_dry_run()

        canary_checks: list[str] = []
        canary_missing: list[str] = []
        for pattern, label in {
            "rollingUpdate": "rolling update strategy",
            "maxSurge: 1": "max surge configured",
            "maxUnavailable: 0": "max unavailable configured",
            "readinessProbe": "readiness probe",
            "livenessProbe": "liveness probe",
        }.items():
            if pattern in manifest:
                canary_checks.append(f"{label} present")
            else:
                canary_missing.append(f"{label} missing")

        rollback_checks: list[str] = []
        rollback_missing: list[str] = []
        for pattern, label in {
            "replicas: 2": "baseline replica count",
            "imagePullPolicy: IfNotPresent": "stable image pull policy",
            "rollingUpdate": "rollback-compatible strategy",
        }.items():
            if pattern in manifest:
                rollback_checks.append(f"{label} present")
            else:
                rollback_missing.append(f"{label} missing")

        canary_ready = not canary_missing
        rollback_ready = not rollback_missing
        ready = not missing and (kubectl_result["ready"] or not kubectl_result["available"]) and canary_ready and rollback_ready

        if not missing and not kubectl_result["available"]:
            ready = canary_ready and rollback_ready

        if manifest_missing:
            missing.insert(0, f"manifest missing: {self.manifest_path}")
            ready = False

        return {
            "overall_status": "ready" if ready else "not_ready",
            "ready": ready,
            "manifest_path": str(self.manifest_path),
            "checks": checks + [kubectl_result["check"]],
            "missing_checks": missing,
            "kubectl": kubectl_result,
            "canary": {
                "ready": canary_ready,
                "checks": canary_checks,
                "missing_checks": canary_missing,
                "subset_ratio": 0.2,
                "expected_error_rate": 0.05,
            },
            "rollback": {
                "ready": rollback_ready,
                "checks": rollback_checks,
                "missing_checks": rollback_missing,
                "rollback_command": "kubectl rollout undo deployment/platform-api -n ns-platform-core",
                "expected_recovery": "stable replicas restored",
            },
            "release_gate_ready": ready,
        }

    def get_live_rollout_proof(self) -> dict:
        rehearsal = self.get_rollout_rehearsal()
        observability = self._observability_service.get_observability_verification()
        if not rehearsal["ready"]:
            release_gate_decision = "BLOCK"
            return {
                "overall_status": "not_ready",
                "ready": False,
                "rehearsal": rehearsal,
                "observability": observability,
                "smoke": {
                    "approved": False,
                    "error_rate": 1.0,
                    "subset": [],
                    "action": "scale_resource",
                    "message": "rollout rehearsal not ready",
                },
                "rollback": {
                    "success": False,
                    "status": "not_run",
                    "message": "rollout rehearsal not ready",
                },
                "checks": ["rollout rehearsal not ready"],
                "release_gate_ready": False,
                "release_gate_decision": release_gate_decision,
            }

        smoke_context = {
            "incident_id": "rollout-smoke",
            "environment": "prod",
            "chaos_score": 0.02,
            "targets": ["platform-api", "runtime-worker", "analytics-worker", "predictive-worker", "frontend"],
            "previous_replicas": 2,
            "namespace": "ns-platform-core",
            "deployment_name": "platform-api",
            "service": "api",
        }
        decision = {"confidence": 0.98}
        smoke = run_canary("scale_resource", smoke_context, decision)
        rollback = rollback_action(
            "scale_resource",
            smoke_context,
            execution_result={
                "previous_replicas": 2,
                "result": {"previous_replicas": 2},
            },
        )
        ready = bool(smoke["approved"] and rollback.get("success") and observability["ready"])
        release_gate_decision = "ALLOW" if ready else "BLOCK"
        return {
            "overall_status": "ready" if ready else "not_ready",
            "ready": ready,
            "rehearsal": rehearsal,
            "observability": observability,
            "smoke": smoke,
            "rollback": rollback,
            "checks": [
                f"canary smoke {'approved' if smoke['approved'] else 'rejected'}",
                f"rollback {'verified' if rollback.get('success') else 'failed'}",
                f"observability {'ready' if observability['ready'] else 'not_ready'}",
            ],
            "release_gate_ready": ready,
            "release_gate_decision": release_gate_decision,
        }
