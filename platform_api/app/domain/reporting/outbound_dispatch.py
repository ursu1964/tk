from __future__ import annotations


def select_template_for_channel(channel_code: str) -> str:
    if channel_code == "email_digest":
        return "executive_summary_email"
    if channel_code == "ops_review_queue":
        return "ops_review_email"
    if channel_code == "management_briefing":
        return "management_briefing_email"
    return "executive_summary_email"
