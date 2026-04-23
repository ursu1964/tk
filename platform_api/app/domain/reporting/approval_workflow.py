from __future__ import annotations


def derive_governance_status(*, quality_checks: list[dict]) -> dict:
    has_fail = any(item["status"] == "fail" for item in quality_checks)
    has_warn = any(item["status"] == "warn" for item in quality_checks)

    if has_fail:
        return {
            "overall_quality": "fail",
            "release_ready": False,
            "approval_required": True,
        }

    if has_warn:
        return {
            "overall_quality": "warn",
            "release_ready": True,
            "approval_required": True,
        }

    return {
        "overall_quality": "pass",
        "release_ready": True,
        "approval_required": False,
    }
