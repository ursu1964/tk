from __future__ import annotations


def build_traceability_summary(*, delivery_logs: list[dict], release_logs: list[dict]) -> list[str]:
    if not release_logs:
        return ["No release history recorded for this snapshot."]

    delivered = sum(1 for row in delivery_logs if row["delivery_state"] == "delivered")
    failed = sum(1 for row in delivery_logs if row["delivery_state"] == "failed")
    queued = sum(1 for row in delivery_logs if row["delivery_state"] == "queued")

    summary = [
        f"{len(release_logs)} release event(s) recorded.",
        f"{delivered} delivery target(s) reached delivered state.",
        f"{failed} delivery target(s) failed.",
        f"{queued} delivery target(s) remain queued.",
    ]

    if failed > 0:
        summary.append("Post-release follow-up is required because at least one delivery target failed.")

    return summary
