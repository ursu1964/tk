#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


REQUIRED_SECTIONS = [
    "## 1. Deployment Verification",
    "## 2. Health Verification",
    "## 3. Observability Verification",
    "## 4. Promotion Gate Verification",
    "## 5. Release Verdict Consistency",
    "## 6. Rollback Verification",
    "## 7. Shadow-Mode Validation",
    "## 8. Security Verification",
    "## 9. Evidence Archive",
    "## 10. Final Decision",
]

REQUIRED_ARTIFACT_KEYS = [
    "smoke_summary_json",
    "smoke_summary_md",
    "verify_handoff_json",
    "verify_handoff_md",
    "approval_handoff_json",
    "approval_handoff_md",
    "deploy_handoff_json",
    "deploy_handoff_md",
    "rollback_handoff_json",
    "rollback_handoff_md",
    "shadow_summary_json",
    "shadow_summary_md",
]


def _load_json(path: str) -> dict[str, Any]:
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(path)
    return json.loads(file_path.read_text(encoding="utf-8"))


def _artifact_present(path: str | None) -> bool:
    return bool(path and path.strip() and path.strip().lower() != "n/a")


def validate(
    report: dict[str, Any],
    markdown: str,
    required_artifacts: list[str] | None = None,
    artifact_index: dict[str, Any] | None = None,
) -> dict[str, Any]:
    missing: list[str] = []
    warnings: list[str] = []

    metadata = report.get("metadata") or {}
    for key in ("environment", "namespace", "image_tag", "deploy_workflow_run", "verify_workflow_run", "rollback_workflow_run"):
        if not _artifact_present(str(metadata.get(key) or "")):
            warnings.append(f"report.metadata.{key} is missing")

    deploy = report.get("deploy") or {}
    smoke = report.get("smoke") or {}
    verify = report.get("verify") or {}
    approval = report.get("approval") or {}
    rollback = report.get("rollback") or {}
    shadow = report.get("shadow") or {}

    smoke_decision = (((smoke or {}).get("verdict") or {}).get("release_gate_decision")) if isinstance(smoke, dict) else None
    final_decision = report.get("final_decision")
    if smoke_decision != "ALLOW":
        warnings.append(f"smoke decision is {smoke_decision or 'n/a'}")
    if final_decision != "ALLOW":
        warnings.append(f"final decision is {final_decision or 'n/a'}")

    sections_present = [section for section in REQUIRED_SECTIONS if section in markdown]
    for section in REQUIRED_SECTIONS:
        if section not in sections_present:
            missing.append(section)

    for key, section in (("deploy", deploy), ("approval", approval), ("rollback", rollback), ("shadow", shadow)):
        if not section:
            warnings.append(f"report.{key} is empty")

    if artifact_index and required_artifacts:
        index_artifacts = {item.get("name"): item for item in artifact_index.get("artifacts", []) if isinstance(item, dict)}
        for key in required_artifacts:
            item = index_artifacts.get(key)
            if not item or not item.get("present"):
                missing.append(key)

    complete = not missing and smoke_decision == "ALLOW" and final_decision == "ALLOW"
    return {
        "complete": complete,
        "verdict_ok": smoke_decision == "ALLOW" and final_decision == "ALLOW",
        "missing": missing,
        "warnings": warnings,
        "sections_present": sections_present,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a rendered release report for completeness.")
    parser.add_argument("--report-json", required=True)
    parser.add_argument("--report-md", required=True)
    parser.add_argument("--artifact-index-json", default="")
    parser.add_argument("--required-artifact", action="append", default=[])
    parser.add_argument("--require-allow", action="store_true", default=False)
    args = parser.parse_args()

    report = _load_json(args.report_json)
    markdown = Path(args.report_md).read_text(encoding="utf-8")
    artifact_index = _load_json(args.artifact_index_json) if args.artifact_index_json else None
    validation = validate(report, markdown, args.required_artifact, artifact_index)

    if args.require_allow and report.get("final_decision") != "ALLOW":
        validation["missing"].append("final_decision_allow")
        validation["complete"] = False
        validation["verdict_ok"] = False

    if artifact_index:
        if not artifact_index.get("complete"):
            validation["missing"].extend(artifact_index.get("missing", []))
            validation["warnings"].extend(artifact_index.get("warnings", []))
            validation["complete"] = False
            validation["verdict_ok"] = False

    print(json.dumps(validation, indent=2, sort_keys=True))
    if not validation["complete"] or not validation["verdict_ok"]:
        raise SystemExit(1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
