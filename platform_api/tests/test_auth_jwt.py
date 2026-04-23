from __future__ import annotations

import jwt
from fastapi.security import HTTPAuthorizationCredentials

from app.core.auth import get_current_principal
from app.core.config import settings


def test_get_current_principal_uses_jwt_claims(monkeypatch):
    monkeypatch.setattr(settings, "AUTH_ENABLED", True)
    monkeypatch.setattr(settings, "AUTH_JWT_SECRET", "test-secret")
    monkeypatch.setattr(settings, "AUTH_JWT_PUBLIC_KEY", None)
    monkeypatch.setattr(settings, "AUTH_JWT_ALGORITHMS", "HS256")
    monkeypatch.setattr(settings, "AUTH_JWT_ISSUER", "https://issuer.example")
    monkeypatch.setattr(settings, "AUTH_JWT_AUDIENCE", "platform-api")

    token = jwt.encode(
        {
            "sub": "user-123",
            "preferred_username": "alex",
            "roles": ["viewer", "operator"],
            "iss": "https://issuer.example",
            "aud": "platform-api",
        },
        "test-secret",
        algorithm="HS256",
    )

    principal = get_current_principal(
        credentials=HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
    )

    assert principal.user_id == "user-123"
    assert principal.role == "operator"
    assert principal.token == token
    assert principal.claims["preferred_username"] == "alex"
