from __future__ import annotations


def classify_failure(exc: Exception) -> dict:
    name = exc.__class__.__name__.lower()

    if "timeout" in name:
        return {"reason_code": "PROVIDER_TIMEOUT", "retryable": True}

    if "auth" in name or "login" in name:
        return {"reason_code": "PROVIDER_AUTH", "retryable": False}

    if "value" in name or "key" in name:
        return {"reason_code": "PAYLOAD_INVALID", "retryable": False}

    return {"reason_code": "EXECUTION_ERROR", "retryable": True}
