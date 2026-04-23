from __future__ import annotations


def build_readiness_report(*, db_ok: bool, provider_ok: bool, worker_enabled: bool, migrations_ok: bool) -> dict:
    checks = [
        "database connectivity ok" if db_ok else "database connectivity failed",
        "provider connectivity ok" if provider_ok else "provider connectivity failed",
        "worker enabled" if worker_enabled else "worker not enabled",
        "migrations applied" if migrations_ok else "migrations not confirmed",
    ]

    overall_status = "ready" if all([db_ok, provider_ok, worker_enabled, migrations_ok]) else "not_ready"

    return {
        "overall_status": overall_status,
        "checks": checks,
    }
