from __future__ import annotations

from typing import Any

import httpx

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class BaseMcpClient:
    def __init__(self, base_url: str | None = None, timeout_seconds: int | None = None, token: str | None = None) -> None:
        self.base_url = (base_url or "").rstrip("/")
        self.timeout_seconds = timeout_seconds or settings.MCP_TIMEOUT_SECONDS
        self.token = token

    def enabled(self) -> bool:
        return bool(self.base_url)

    def _request_json(
        self,
        method: str,
        path: str,
        *,
        json_body: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        if not self.enabled():
            return None

        url = f"{self.base_url}/{path.lstrip('/')}"
        headers: dict[str, str] = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.request(method, url, json=json_body, params=params, headers=headers)
                response.raise_for_status()
                payload = response.json()
                return payload if isinstance(payload, dict) else {"items": payload}
        except Exception as exc:  # pragma: no cover - remote integration fallback
            logger.info("mcp request failed for %s %s: %s", method, url, exc)
            return None

    def get_json(self, path: str, *, params: dict[str, Any] | None = None) -> dict[str, Any] | None:
        return self._request_json("GET", path, params=params)

    def post_json(self, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any] | None:
        return self._request_json("POST", path, json_body=payload)
