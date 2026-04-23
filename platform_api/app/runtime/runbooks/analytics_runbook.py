from __future__ import annotations


def analytics_runbook(job, result):
    if result.get("correlation_score", 1) < 0.3:
        print(f"[WARN] Low correlation detected for job {job['id']}")

    if result.get("duration", 0) > 10:
        print(f"[WARN] Slow analytics job {job['id']}")


def sla_runbook(incident):
    if incident.priority == 1:
        print("[WARN] Trigger on-call")

    if getattr(incident, "reopen_count", 0) > 3:
        print("[WARN] Flag instability")
