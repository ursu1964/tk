from __future__ import annotations

try:
    import redis
except Exception:  # pragma: no cover
    redis = None


def acquire_lock(key: str, ttl: int = 60) -> bool:
    if redis is None:
        return True

    client = redis.Redis()
    return bool(client.set(key, "1", nx=True, ex=ttl))


def release_lock(key: str) -> None:
    if redis is None:
        return

    client = redis.Redis()
    client.delete(key)
