from __future__ import annotations


def resolve_recipients(group_code: str | None) -> list[str]:
    mapping = {
        "platform_leadership": ["leadership@example.local"],
        "ops_team": ["ops@example.local"],
        "incident_managers": ["incidents@example.local"],
        "service_owners": ["owners@example.local"],
        "executive_review": ["executive-review@example.local"],
    }
    return mapping.get(group_code or "", [])
