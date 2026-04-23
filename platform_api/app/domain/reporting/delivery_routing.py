from __future__ import annotations


def build_delivery_matrix(*, channels: list[dict], groups: list[dict]) -> list[tuple[str, str]]:
    routes: list[tuple[str, str]] = []

    enabled_channels = {
        item["channel_code"]
        for item in channels
        if item.get("enabled", False)
    }

    for group in groups:
        if not group.get("enabled", False):
            continue

        for channel_code in group.get("allowed_channels", []):
            if channel_code in enabled_channels:
                routes.append((channel_code, group["group_code"]))

    return routes
