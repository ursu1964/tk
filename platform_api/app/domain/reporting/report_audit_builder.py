from __future__ import annotations


def build_generation_audit_events(
    *,
    snapshot_id: str,
    actor: str | None,
    report_type: str,
    preset: str | None,
) -> list[dict]:
    return [
        {
            "snapshot_id": snapshot_id,
            "event_type": "report_generated",
            "actor": actor,
            "details": {
                "report_type": report_type,
                "preset": preset,
            },
            "note": "Report snapshot generated.",
        }
    ]
