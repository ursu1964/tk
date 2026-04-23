from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import jwt
from fastapi import Depends, Header, HTTPException, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError

from app.core.config import settings

bearer_scheme = HTTPBearer(auto_error=False)
_ROLE_PRIORITY = ("admin", "manager", "operator", "viewer")


@dataclass
class Principal:
    user_id: str
    role: str
    token: str | None = None
    claims: dict[str, Any] | None = None


def _jwt_algorithms() -> list[str]:
    algorithms = [item.strip() for item in settings.AUTH_JWT_ALGORITHMS.split(",") if item.strip()]
    return algorithms or ["HS256"]


def _jwt_key() -> str:
    if settings.AUTH_JWT_PUBLIC_KEY:
        return settings.AUTH_JWT_PUBLIC_KEY
    if settings.AUTH_JWT_SECRET:
        return settings.AUTH_JWT_SECRET
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="JWT auth is enabled but no signing key is configured",
    )


def _extract_roles(claims: dict[str, Any]) -> list[str]:
    candidates: list[Any] = []
    for key in ("roles", "role", "groups", "scope"):
        value = claims.get(key)
        if value:
            candidates.append(value)
    realm_access = claims.get("realm_access")
    if isinstance(realm_access, dict) and realm_access.get("roles"):
        candidates.append(realm_access.get("roles"))

    flattened: list[str] = []
    for candidate in candidates:
        if isinstance(candidate, str):
            flattened.extend(part.strip() for part in candidate.replace(",", " ").split() if part.strip())
        elif isinstance(candidate, (list, tuple, set)):
            flattened.extend(str(item).strip() for item in candidate if str(item).strip())
    return [role for role in flattened if role]


def _resolve_role(claims: dict[str, Any]) -> str:
    roles = {role.lower() for role in _extract_roles(claims)}
    for role in _ROLE_PRIORITY:
        if role in roles:
            return role
    preferred = claims.get("preferred_role") or claims.get("role")
    if isinstance(preferred, str) and preferred.strip():
        return preferred.strip().lower()
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Token does not contain an allowed role claim")


def _decode_jwt(token: str) -> dict[str, Any]:
    options = {"require": ["sub"]}
    kwargs: dict[str, Any] = {
        "key": _jwt_key(),
        "algorithms": _jwt_algorithms(),
        "options": options,
    }
    if settings.AUTH_JWT_ISSUER:
        kwargs["issuer"] = settings.AUTH_JWT_ISSUER
    if settings.AUTH_JWT_AUDIENCE:
        kwargs["audience"] = settings.AUTH_JWT_AUDIENCE
    try:
        decoded = jwt.decode(token, **kwargs)
    except InvalidTokenError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Token is not valid") from exc
    if not isinstance(decoded, dict):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Token payload is invalid")
    return decoded


def get_current_principal(
    role: str | None = Query(default=None),
    x_user_role: str | None = Header(default=None, alias="X-User-Role"),
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> Principal:
    if settings.AUTH_ENABLED:
        if credentials is None or not credentials.credentials:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
        token = credentials.credentials
        claims = _decode_jwt(token)
        resolved_role = _resolve_role(claims)
        user_id = str(claims.get("sub") or claims.get("preferred_username") or claims.get("email") or token[:8])
        return Principal(user_id=user_id, role=resolved_role, token=token, claims=claims)

    resolved_role = role or x_user_role or settings.AUTH_DEFAULT_ROLE
    return Principal(user_id="local-user", role=resolved_role, token=credentials.credentials if credentials else None)
