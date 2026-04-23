from __future__ import annotations


def _current_distribution_state(distribution: dict | None) -> str | None:
    if not distribution:
        return None
    return distribution.get("state")


def evaluate_release_policy(*, governance: dict, approval: dict | None, distribution: dict | None) -> list[dict]:
    decisions: list[dict] = []

    overall_quality = governance.get("overall_quality", "fail")
    approval_state = approval.get("state") if approval else None
    distribution_state = _current_distribution_state(distribution)

    def add(action: str, allowed: bool, reason: str, policy_code: str | None) -> None:
        decisions.append(
            {
                "action": action,
                "allowed": allowed,
                "reason": reason,
                "policy_code": policy_code,
            }
        )

    add("preview", True, "Preview is always allowed.", None)

    export_allowed = overall_quality != "fail" and distribution_state != "released"
    export_reason = "PDF export allowed." if export_allowed else "PDF export blocked for failing or released reports."
    export_code = None
    if overall_quality == "fail":
        export_code = "POLICY_EXPORT_FAIL_BLOCK"
    elif distribution_state == "released":
        export_code = "POLICY_EXPORT_RELEASED_BLOCK"
    add("export_pdf", export_allowed, export_reason, export_code)

    release_allowed = overall_quality != "fail" and approval_state == "approved" and distribution_state != "superseded"
    if distribution_state == "blocked":
        release_allowed = False

    release_reason = (
        "Release requires approved state and non-failing governance quality."
        if not release_allowed
        else "Release allowed."
    )
    release_code = None
    if not release_allowed:
        if overall_quality == "fail":
            release_code = "POLICY_RELEASE_QUALITY_FAIL"
        elif approval_state != "approved":
            release_code = "POLICY_RELEASE_APPROVAL_REQUIRED"
        elif distribution_state == "blocked":
            release_code = "POLICY_RELEASE_BLOCKED_STATE"
        elif distribution_state == "superseded":
            release_code = "POLICY_RELEASE_SUPERSEDED_STATE"

    add("release", release_allowed, release_reason, release_code)

    return decisions
