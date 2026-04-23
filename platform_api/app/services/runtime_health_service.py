from __future__ import annotations

import json
import socket
from urllib import error, request

from sqlalchemy.orm import Session

from app.core.config import settings
from app.domain.reporting.deployment_readiness import build_readiness_report
from app.domain.reporting.runtime_health import build_runtime_health
from app.repositories.runtime_repository import RuntimeRepository
from app.services.prometheus_service import PrometheusService


class RuntimeHealthService:
    def __init__(self, db: Session) -> None:
        self.repo = RuntimeRepository(db)
        self.prometheus = PrometheusService()

    def _provider_ok(self) -> bool:
        if settings.EMAIL_PROVIDER == "mock":
            return True
        if settings.EMAIL_PROVIDER == "smtp":
            return bool(settings.SMTP_HOST)
        return False

    def _temporal_ok(self) -> bool:
        if not settings.TEMPORAL_ENABLED:
            return False

        host, _, port_str = settings.TEMPORAL_HOST.partition(":")
        port = int(port_str or "7233")
        try:
            with socket.create_connection((host, port), timeout=2):
                return True
        except OSError:
            return False

    def get_live(self) -> dict:
        return {"live": True}

    def get_ready(self) -> dict:
        db_ok = self.repo.check_db()
        provider_ok = self._provider_ok()
        worker_enabled = settings.OUTBOUND_WORKER_ENABLED
        temporal_ok = self._temporal_ok()

        health = build_runtime_health(
            db_ok=db_ok,
            worker_enabled=worker_enabled,
            provider_ok=provider_ok,
        )
        health["temporal_ok"] = temporal_ok
        health["details"].append("temporal reachable" if temporal_ok else "temporal unavailable")
        health["ready"] = bool(health["ready"] and temporal_ok if settings.TEMPORAL_ENABLED else health["ready"])
        return health

    def get_deployment_readiness(self) -> dict:
        db_ok = self.repo.check_db()
        provider_ok = self._provider_ok()
        worker_enabled = settings.OUTBOUND_WORKER_ENABLED
        migrations_ok = True
        temporal_ok = self._temporal_ok()

        readiness = build_readiness_report(
            db_ok=db_ok,
            provider_ok=provider_ok,
            worker_enabled=worker_enabled,
            migrations_ok=migrations_ok,
        )
        readiness["checks"].append("temporal reachable" if temporal_ok else "temporal unavailable")
        readiness["overall_status"] = "ready" if readiness["overall_status"] == "ready" and (temporal_ok or not settings.TEMPORAL_ENABLED) else "not_ready"
        readiness["release_gate_decision"] = "ALLOW" if readiness["overall_status"] == "ready" else "BLOCK"
        return readiness

    def get_production_verification(self) -> dict:
        readiness = self.get_deployment_readiness()
        runtime = self.get_ready()
        observability = self.get_observability_verification()
        observability_ok = bool(observability.get("ready"))
        overall_ready = bool(
            readiness["overall_status"] == "ready"
            and runtime["ready"]
            and observability_ok
        )

        return {
            "overall_status": "ready" if overall_ready else "not_ready",
            "ready": overall_ready,
            "deployment_readiness": readiness,
            "runtime_health": runtime,
            "observability": observability,
            "checks": [
                f"deployment readiness: {readiness['overall_status']}",
                f"runtime health: {'ready' if runtime['ready'] else 'not_ready'}",
                f"observability: {'ready' if observability_ok else 'not_ready'}",
            ],
            "release_gate_decision": "ALLOW" if overall_ready else "BLOCK",
        }

    def _probe_json(self, base_url: str | None, path: str) -> dict:
        if not base_url:
            return {"available": False, "status": "not_configured", "details": {}}

        url = f"{base_url.rstrip('/')}{path}"
        req = request.Request(url, headers={"Accept": "application/json"})
        try:
            with request.urlopen(req, timeout=5) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except (error.URLError, TimeoutError, ValueError, OSError) as exc:
            return {"available": False, "status": "unavailable", "error": str(exc), "details": {}}

        return {"available": True, "status": "available", "details": payload}

    def get_observability_verification(self) -> dict:
        prometheus_metrics = self.prometheus.live_metrics()
        prometheus_alerts = self.prometheus.active_alerts()
        grafana = self._probe_json(settings.GRAFANA_URL, "/api/health")
        alertmanager = self._probe_json(settings.ALERTMANAGER_URL, "/api/v2/status")

        dashboard_ready = bool(grafana.get("available") and grafana.get("status") == "available")
        alerts_ready = bool(prometheus_alerts.get("available") or alertmanager.get("available"))
        prometheus_ready = bool(prometheus_metrics.get("available"))

        alert_visibility = {
            "prometheus_alerts": prometheus_alerts,
            "alertmanager": alertmanager,
            "alerts_ready": alerts_ready,
        }
        dashboard_visibility = {
            "grafana": grafana,
            "dashboard_ready": dashboard_ready,
            "dashboard_path": settings.OBSERVABILITY_DASHBOARD_PATH,
        }

        checks = [
            f"prometheus: {'ready' if prometheus_ready else 'not_ready'}",
            f"grafana dashboard: {'ready' if dashboard_ready else 'not_ready'}",
            f"alert visibility: {'ready' if alerts_ready else 'not_ready'}",
        ]
        overall_ready = bool(prometheus_ready and dashboard_ready and alerts_ready)

        return {
            "overall_status": "ready" if overall_ready else "not_ready",
            "ready": overall_ready,
            "prometheus": {
                "ready": prometheus_ready,
                "metrics": prometheus_metrics,
            },
            "dashboard": dashboard_visibility,
            "alerts": alert_visibility,
            "checks": checks,
            "release_gate_ready": overall_ready,
        }
