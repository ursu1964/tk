#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def _build_markdown(payload: dict) -> str:
    lines = [
        f"# Self-Healing Handoff - {payload['stage'].replace('_', ' ').title()}",
        "",
        f"- Generated at: {payload['generated_at']}",
        f"- Stage: {payload['stage']}",
        f"- Issue type: {payload['issue_type']}",
        f"- Issue source: {payload['issue_source']}",
        f"- Summary: {payload['summary']}",
        f"- Validation status: {payload['validation_status']}",
        f"- Approval status: {payload['approval_status']}",
        f"- Apply status: {payload['apply_status']}",
        f"- Verification status: {payload['verification_status']}",
        f"- Rollback status: {payload['rollback_status']}",
        "",
        "## Notes",
    ]
    for note in payload.get("notes", []):
        lines.append(f"- {note}")
    lines.extend(
        [
            "",
            "## Evidence",
            f"- Artifact path: {payload.get('artifact_path') or 'n/a'}",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Write self-healing handoff evidence.")
    parser.add_argument("--stage", required=True)
    parser.add_argument("--issue-type", default="unknown")
    parser.add_argument("--issue-source", default="manual")
    parser.add_argument("--summary", default="")
    parser.add_argument("--validation-status", default="pending")
    parser.add_argument("--approval-status", default="pending")
    parser.add_argument("--apply-status", default="blocked")
    parser.add_argument("--verification-status", default="pending")
    parser.add_argument("--rollback-status", default="not_requested")
    parser.add_argument("--artifact-path", default="")
    parser.add_argument("--note", action="append", default=[])
    parser.add_argument("--out-json", required=True)
    parser.add_argument("--out-md", required=True)
    args = parser.parse_args()

    payload = {
        "stage": args.stage,
        "issue_type": args.issue_type,
        "issue_source": args.issue_source,
        "summary": args.summary,
        "validation_status": args.validation_status,
        "approval_status": args.approval_status,
        "apply_status": args.apply_status,
        "verification_status": args.verification_status,
        "rollback_status": args.rollback_status,
        "artifact_path": args.artifact_path,
        "notes": args.note,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }

    out_json = Path(args.out_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")

    out_md = Path(args.out_md)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(_build_markdown(payload), encoding="utf-8")

    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
