from __future__ import annotations


def build_release_entry(
    *,
    snapshot_id: str,
    actor: str | None,
    release_state: str,
    channel_codes: list[str],
    group_codes: list[str],
    note: str | None,
) -> dict:
    return {
        "snapshot_id": snapshot_id,
        "actor": actor,
        "release_state": release_state,
        "channel_codes": channel_codes,
        "group_codes": group_codes,
        "note": note,
    }
