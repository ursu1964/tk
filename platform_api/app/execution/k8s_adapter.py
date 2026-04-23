from __future__ import annotations

import json
import os
import ssl
from dataclasses import dataclass
from typing import Any
from urllib import error, request

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class KubernetesScaleResult:
    status: str
    deployment: str
    namespace: str
    replicas: int
    source: str
    message: str | None = None


class KubernetesAdapter:
    def __init__(self) -> None:
        self.enabled = settings.KUBERNETES_ENABLED
        self.api_server = (settings.KUBERNETES_API_SERVER or "").rstrip("/")
        self.namespace = settings.KUBERNETES_NAMESPACE
        self.token_path = settings.KUBERNETES_TOKEN_PATH
        self.ca_cert_path = settings.KUBERNETES_CA_CERT_PATH
        self.insecure_skip_tls_verify = settings.KUBERNETES_INSECURE_SKIP_TLS_VERIFY

    def available(self) -> bool:
        return self.enabled and bool(self.api_server)

    def _load_token(self) -> str | None:
        try:
            with open(self.token_path, encoding="utf-8") as handle:
                token = handle.read().strip()
        except OSError:
            return None
        return token or None

    def _ssl_context(self) -> ssl.SSLContext | None:
        if self.insecure_skip_tls_verify:
            return ssl._create_unverified_context()

        if self.ca_cert_path and os.path.exists(self.ca_cert_path):
            return ssl.create_default_context(cafile=self.ca_cert_path)

        return None

    def get_deployment_scale(self, name: str, namespace: str | None = None) -> dict[str, Any]:
        target_namespace = namespace or self.namespace
        if not self.available():
            return {
                "status": "unavailable",
                "deployment": name,
                "namespace": target_namespace,
                "replicas": None,
                "source": "kubernetes-disabled",
                "message": "kubernetes integration is disabled or unavailable",
            }

        token = self._load_token()
        if not token:
            return {
                "status": "unavailable",
                "deployment": name,
                "namespace": target_namespace,
                "replicas": None,
                "source": "missing-token",
                "message": "service account token not available",
            }

        url = f"{self.api_server}/apis/apps/v1/namespaces/{target_namespace}/deployments/{name}"
        req = request.Request(
            url,
            method="GET",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
            },
        )

        context = self._ssl_context()
        try:
            with request.urlopen(req, context=context, timeout=10) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except (error.URLError, TimeoutError, ValueError, OSError) as exc:
            logger.warning(
                "kubernetes get deployment scale failed deployment=%s namespace=%s error=%s",
                name,
                target_namespace,
                exc,
            )
            return {
                "status": "failed",
                "deployment": name,
                "namespace": target_namespace,
                "replicas": None,
                "source": "kubernetes-api",
                "message": str(exc),
            }

        return {
            "status": "fetched",
            "deployment": name,
            "namespace": target_namespace,
            "replicas": int((payload.get("spec") or {}).get("replicas") or 0),
            "source": "kubernetes-api",
            "payload": payload,
        }

    def scale_deployment(self, name: str, replicas: int, namespace: str | None = None) -> dict[str, Any]:
        target_namespace = namespace or self.namespace
        if not self.available():
            return KubernetesScaleResult(
                status="dry_run",
                deployment=name,
                namespace=target_namespace,
                replicas=replicas,
                source="kubernetes-disabled",
                message="kubernetes integration is disabled or unavailable",
            ).__dict__

        token = self._load_token()
        if not token:
            return KubernetesScaleResult(
                status="unavailable",
                deployment=name,
                namespace=target_namespace,
                replicas=replicas,
                source="missing-token",
                message="service account token not available",
            ).__dict__

        url = f"{self.api_server}/apis/apps/v1/namespaces/{target_namespace}/deployments/{name}"
        body = json.dumps({"spec": {"replicas": replicas}}).encode("utf-8")
        req = request.Request(
            url,
            data=body,
            method="PATCH",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/merge-patch+json",
                "Accept": "application/json",
            },
        )

        context = self._ssl_context()
        try:
            with request.urlopen(req, context=context, timeout=10) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except (error.URLError, TimeoutError, ValueError, OSError) as exc:
            logger.warning(
                "kubernetes scale failed deployment=%s namespace=%s replicas=%s error=%s",
                name,
                target_namespace,
                replicas,
                exc,
            )
            return KubernetesScaleResult(
                status="failed",
                deployment=name,
                namespace=target_namespace,
                replicas=replicas,
                source="kubernetes-api",
                message=str(exc),
            ).__dict__

        return {
            "status": "scaled",
            "deployment": name,
            "namespace": target_namespace,
            "replicas": replicas,
            "source": "kubernetes-api",
            "payload": payload,
        }
