from __future__ import annotations


def build_scale_readiness(*, db_ok: bool, worker_enabled: bool, partition_ok: bool, env_ok: bool, runbook_ok: bool) -> dict:
    checks = [
        "database connectivity ok" if db_ok else "database connectivity failed",
        "worker enabled" if worker_enabled else "worker disabled",
        "partitioning configured" if partition_ok else "partitioning missing",
        "environment separation ok" if env_ok else "environment separation needs review",
        "runbook available" if runbook_ok else "runbook missing",
    ]
    ready = all([db_ok, worker_enabled, partition_ok, env_ok, runbook_ok])
    return {
        "ready": ready,
        "checks": checks,
    }
