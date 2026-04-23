from __future__ import annotations

import json
from urllib import error, request

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class SlackService:
    def dispatch(self, payload: dict) -> dict:
        if not getattr(settings, "SLACK_WEBHOOK_URL", None):
            return {"status": "skipped", "reason": "SLACK_WEBHOOK_URL is not configured"}

        body = json.dumps(payload).encode("utf-8")
        req = request.Request(
            settings.SLACK_WEBHOOK_URL,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with request.urlopen(req, timeout=getattr(settings, "SLACK_WEBHOOK_TIMEOUT_SECONDS", 10)) as response:
                response_body = response.read().decode("utf-8", errors="replace")
                return {
                    "status": "sent",
                    "code": getattr(response, "status", 200),
                    "body": response_body,
                }
        except error.URLError as exc:
            logger.warning("slack dispatch failed: %s", exc)
            return {"status": "failed", "reason": str(exc)}
