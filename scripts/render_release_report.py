#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _load_json(path: str | None) -> dict[str, Any]:
    if not path:
        return {}
    file_path = Path(path)
    if not file_path.is_file():
        return {}
    try:
        return json.loads(file_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _bool_status(value: Any) -> str:
    if value is True:
        return "PASS"
    if value is False:
        return "FAIL"
    return "n/a"


def _check_lookup(checks: list[dict[str, Any]], name: str) -> dict[str, Any]:
    for check in checks:
        if check.get("name") == name:
            return check
    return {}


def _status_from_check(check: dict[str, Any]) -> str:
    if not check:
        return "n/a"
    return "PASS" if check.get("ok") else "FAIL"


def _render_table(rows: list[list[str]]) -> str:
    if not rows:
        return ""
    widths = [max(len(str(row[idx])) for row in rows) for idx in range(len(rows[0]))]
    lines = []
    for index, row in enumerate(rows):
        padded = [str(cell).ljust(widths[idx]) for idx, cell in enumerate(row)]
        lines.append(f"| {' | '.join(padded)} |")
        if index == 0:
            lines.append(f"| {' | '.join('-' * width for width in widths)} |")
    return "\n".join(lines)


def _section(title: str, lines: list[str]) -> list[str]:
    return [f"## {title}", *lines, ""]


def build_report(args: argparse.Namespace) -> tuple[dict[str, Any], str]:
    smoke = _load_json(args.smoke_summary_json)
    verify = _load_json(args.verify_handoff_json)
    deploy = _load_json(args.deploy_handoff_json)
    approval = _load_json(args.approval_handoff_json)
    rollback = _load_json(args.rollback_handoff_json)
    shadow = _load_json(args.shadow_summary_json)

    checks = smoke.get("checks", [])
    verdict = smoke.get("verdict", {})
    reports_ui_outcome = (args.reports_ui_check_outcome or "").strip().lower()
    if reports_ui_outcome == "success":
        reports_ui_result = "PASS"
    elif reports_ui_outcome in {"failure", "cancelled", "timed_out"}:
        reports_ui_result = "FAIL"
    else:
        reports_ui_result = "n/a"

    deploy_status = deploy.get("apply_status") or "n/a"
    verify_status = verify.get("verification_status") or "n/a"
    rollback_status = rollback.get("rollback_status") or "n/a"
    smoke_decision = verdict.get("release_gate_decision") or "n/a"

    deploy_rows = [
        ["Check", "Result", "Evidence", "Status"],
        ["Target environment", args.environment or "n/a", args.deploy_workflow_run or "n/a", "PASS" if args.environment else "n/a"],
        ["Namespace", args.namespace or "n/a", args.namespace or "n/a", "PASS" if args.namespace else "n/a"],
        ["Image tag / version", args.image_tag or "n/a", args.image_tag or "n/a", "PASS" if args.image_tag else "n/a"],
        ["Deployment completed", deploy_status, deploy.get("artifact_path") or "n/a", deploy_status.upper() if deploy_status != "n/a" else "n/a"],
    ]

    health_names = [
        ("backend live", "/health/live"),
        ("backend ready", "/health/ready"),
        ("backend observability", "/health/observability"),
        ("promotion gate", "/health/promotion-gate"),
        ("prometheus", "Prometheus"),
        ("grafana", "Grafana"),
        ("alertmanager", "Alertmanager"),
    ]
    health_rows = [["Endpoint", "Result", "Notes", "Status"]]
    for name, label in health_names:
        check = _check_lookup(checks, name)
        health_rows.append([
            label,
            "PASS" if check.get("ok") else "FAIL" if check else "n/a",
            check.get("message") or "n/a",
            _bool_status(check.get("ok")),
        ])

    observability_rows = [
        ["Component", "Result", "Evidence", "Status"],
        ["Prometheus", _status_from_check(_check_lookup(checks, "prometheus")), smoke.get("prometheus_url") or "n/a", _bool_status(_check_lookup(checks, "prometheus").get("ok"))],
        ["Grafana", _status_from_check(_check_lookup(checks, "grafana")), smoke.get("grafana_url") or "n/a", _bool_status(_check_lookup(checks, "grafana").get("ok"))],
        ["Alerting", _status_from_check(_check_lookup(checks, "alertmanager")), smoke.get("alertmanager_url") or "n/a", _bool_status(_check_lookup(checks, "alertmanager").get("ok"))],
    ]

    promotion_rows = [
        ["Field", "Value"],
        ["Endpoint result", smoke_decision],
        ["Validation source", "live smoke artifact" if smoke else "n/a"],
        ["Pass/fail decision", smoke_decision],
        ["Gate URL", smoke.get("promotion_gate_url") or "n/a"],
    ]

    verdict_rows = [
        ["Field", "Value"],
        ["Smoke artifact result", smoke_decision],
        ["Reports UI result", reports_ui_result],
        ["Reports UI URL", args.reports_ui_url or "n/a"],
        ["Consistency confirmed", "yes" if reports_ui_result == "PASS" and smoke_decision == "ALLOW" else "no" if reports_ui_result != "n/a" else "n/a"],
        ["Smoke JSON", args.smoke_summary_json or "n/a"],
        ["Smoke Markdown", args.smoke_summary_md or "n/a"],
    ]

    rollback_rows = [
        ["Field", "Value"],
        ["Rollback executed", rollback_status if rollback else "not executed"],
        ["Rollback succeeded", rollback_status if rollback else "n/a"],
        ["Prior stable state restored", "yes" if rollback else "n/a"],
        ["Rollback artifact", rollback.get("artifact_path") or "n/a"],
    ]

    shadow_rows = [
        ["Field", "Value"],
        ["Evidence window complete", shadow.get("window_complete", "n/a")],
        ["Decision accuracy", shadow.get("decision_accuracy", "n/a")],
        ["Override rate", shadow.get("override_rate", "n/a")],
        ["Rollback rate", shadow.get("rollback_rate", "n/a")],
        ["Canary rejection rate", shadow.get("canary_rejection_rate", "n/a")],
    ]

    security_rows = [
        ["Field", "Value"],
        ["Auth status", "n/a"],
        ["RBAC status", "n/a"],
        ["Secrets status", "n/a"],
        ["Exposed endpoint review", "n/a"],
        ["Control authorization review", "n/a"],
    ]

    final_decision = smoke_decision if smoke_decision in {"ALLOW", "BLOCK"} else "PENDING"

    md_lines = [
        "# Live Release Report",
        "",
        "## 0. Run Metadata",
        f"- Date: {args.date or datetime.now(timezone.utc).isoformat()}",
        f"- Reviewer: {args.reviewer or 'n/a'}",
        f"- Environment: {args.environment or 'n/a'}",
        f"- Namespace: {args.namespace or 'n/a'}",
        f"- Release version / image tag: {args.image_tag or 'n/a'}",
        f"- Deploy workflow run: {args.deploy_workflow_run or 'n/a'}",
        f"- Verify workflow run: {args.verify_workflow_run or 'n/a'}",
        f"- Rollback workflow run: {args.rollback_workflow_run or 'n/a'}",
        "",
        "## 1. Deployment Verification",
        _render_table(deploy_rows),
        "",
        "## 2. Health Verification",
        _render_table(health_rows),
        "",
        "## 3. Observability Verification",
        _render_table(observability_rows),
        "",
        "## 4. Promotion Gate Verification",
        _render_table(promotion_rows),
        "",
        "## 5. Release Verdict Consistency",
        _render_table(verdict_rows),
        "",
        "## 6. Rollback Verification",
        _render_table(rollback_rows),
        "",
        "## 7. Shadow-Mode Validation",
        _render_table(shadow_rows),
        "",
        "## 8. Security Verification",
        _render_table(security_rows),
        "",
        "## 9. Evidence Archive",
        f"- Smoke artifact stored: {args.smoke_summary_json or 'n/a'}",
        f"- Gate verdict stored: {args.verify_handoff_json or 'n/a'}",
        f"- Rollback result stored: {args.rollback_handoff_json or 'n/a'}",
        f"- Shadow summary stored: {args.shadow_summary_json or 'n/a'}",
        f"- Security notes stored: {args.security_notes or 'n/a'}",
        f"- Release report stored: {args.output_md}",
        "",
        "## 10. Final Decision",
        f"- Decision: {final_decision}",
        f"- Justification: {verdict.get('reason') or 'derived from live smoke evidence'}",
        f"- Review status: {'UI evidence available' if reports_ui_result in {'PASS', 'FAIL'} else 'UI evidence unavailable'}",
    ]

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "metadata": {
            "date": args.date,
            "reviewer": args.reviewer,
            "environment": args.environment,
            "namespace": args.namespace,
            "image_tag": args.image_tag,
            "deploy_workflow_run": args.deploy_workflow_run,
            "verify_workflow_run": args.verify_workflow_run,
            "rollback_workflow_run": args.rollback_workflow_run,
        },
        "deploy": deploy,
        "smoke": smoke,
        "verify": verify,
        "approval": approval,
        "rollback": rollback,
        "shadow": shadow,
        "security_notes": args.security_notes,
        "reports_ui_url": args.reports_ui_url,
        "final_decision": final_decision,
    }

    return payload, "\n".join(md_lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Render a live release report from workflow artifacts.")
    parser.add_argument("--output-md", required=True)
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--smoke-summary-json", default="")
    parser.add_argument("--smoke-summary-md", default="")
    parser.add_argument("--verify-handoff-json", default="")
    parser.add_argument("--approval-handoff-json", default="")
    parser.add_argument("--deploy-handoff-json", default="")
    parser.add_argument("--rollback-handoff-json", default="")
    parser.add_argument("--shadow-summary-json", default="")
    parser.add_argument("--reports-ui-url", default="")
    parser.add_argument("--reports-ui-check-outcome", default="")
    parser.add_argument("--security-notes", default="")
    parser.add_argument("--date", default="")
    parser.add_argument("--reviewer", default="")
    parser.add_argument("--environment", default="")
    parser.add_argument("--namespace", default="")
    parser.add_argument("--image-tag", default="")
    parser.add_argument("--deploy-workflow-run", default="")
    parser.add_argument("--verify-workflow-run", default="")
    parser.add_argument("--rollback-workflow-run", default="")
    args = parser.parse_args()

    payload, markdown = build_report(args)

    output_json = Path(args.output_json)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")

    output_md = Path(args.output_md)
    output_md.parent.mkdir(parents=True, exist_ok=True)
    output_md.write_text(markdown, encoding="utf-8")

    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
