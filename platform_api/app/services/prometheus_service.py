from __future__ import annotations

import json
from urllib import error, parse, request

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class PrometheusService:
    def __init__(self) -> None:
        self.base_url = (settings.PROMETHEUS_URL or "").rstrip("/")
        self.timeout = settings.PROMETHEUS_TIMEOUT_SECONDS

    def available(self) -> bool:
        return bool(self.base_url)

    def query(self, expr: str) -> float:
        if not self.base_url:
            return 0.0

        url = f"{self.base_url}/api/v1/query?{parse.urlencode({'query': expr})}"
        req = request.Request(url, headers={"Accept": "application/json"})

        try:
            with request.urlopen(req, timeout=self.timeout) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except (error.URLError, TimeoutError, ValueError, OSError) as exc:
            logger.warning("prometheus query failed expr=%s error=%s", expr, exc)
            return 0.0

        results = payload.get("data", {}).get("result", [])
        if not results:
            return 0.0

        value = results[0].get("value", [None, "0"])
        try:
            return float(value[1])
        except (TypeError, ValueError, IndexError):
            return 0.0

    def live_metrics(self) -> dict:
        queries = {
            "cpu": 'avg(rate(container_cpu_usage_seconds_total[2m]))',
            "memory": 'avg(container_memory_usage_bytes)',
            "latency_p95": 'histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))',
            "error_rate": 'rate(http_requests_total{status=~"5.."}[5m])',
            "request_rate": 'rate(http_requests_total[1m])',
        }

        metrics = {name: self.query(expr) for name, expr in queries.items()}
        metrics["available"] = self.available()
        metrics["source"] = "prometheus" if self.available() else "unavailable"
        return metrics

    def active_alerts(self) -> dict:
        if not self.base_url:
            return {"available": False, "active": 0, "firing": 0, "source": "unavailable"}

        url = f"{self.base_url}/api/v1/alerts"
        req = request.Request(url, headers={"Accept": "application/json"})

        try:
            with request.urlopen(req, timeout=self.timeout) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except (error.URLError, TimeoutError, ValueError, OSError) as exc:
            logger.warning("prometheus alerts query failed error=%s", exc)
            return {"available": False, "active": 0, "firing": 0, "source": "unavailable"}

        alerts = payload.get("data", {}).get("alerts", [])
        firing = len([alert for alert in alerts if str(alert.get("state") or "").lower() == "firing"])
        active = len(alerts)
        return {
            "available": True,
            "active": active,
            "firing": firing,
            "source": "prometheus",
        }
