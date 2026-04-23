from __future__ import annotations


def build_runtime_health(*, db_ok: bool, worker_enabled: bool, provider_ok: bool) -> dict:
    live = True
    ready = db_ok and provider_ok

    details = [
        "database reachable" if db_ok else "database unreachable",
        "worker enabled" if worker_enabled else "worker disabled",
        "provider reachable" if provider_ok else "provider check failed",
    ]

    return {
        "live": live,
        "ready": ready,
        "db_ok": db_ok,
        "worker_enabled": worker_enabled,
        "provider_ok": provider_ok,
        "details": details,
    }
