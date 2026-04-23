from __future__ import annotations


def build_scale_runbook() -> list[dict]:
    return [
        {
            "step": "Start worker shard 0",
            "command": "uv run python -c \"from app.jobs.outbound_worker import run_worker_loop; run_worker_loop()\"",
            "note": "Use a distinct OUTBOUND_WORKER_PARTITION per process when running more than one worker.",
        },
        {
            "step": "Verify health",
            "command": "curl http://127.0.0.1:8000/health/ready",
            "note": "Readiness should fail if DB or provider checks fail.",
        },
        {
            "step": "Check dead letters",
            "command": "curl http://127.0.0.1:8000/reports/dead-letters",
            "note": "Any terminal failures should be isolated here.",
        },
    ]
