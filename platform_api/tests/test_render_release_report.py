from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def test_render_release_report(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[2]
    script = repo_root / "scripts" / "render_release_report.py"

    smoke_summary = {
        "verdict": {
            "release_gate_decision": "ALLOW",
            "reason": "all cluster checks passed",
        },
        "checks": [
            {"name": "backend live", "ok": True, "message": "ok"},
            {"name": "backend ready", "ok": True, "message": "ok"},
            {"name": "backend observability", "ok": True, "message": "ok"},
            {"name": "promotion gate", "ok": True, "message": "ok"},
            {"name": "prometheus", "ok": True, "message": "ok"},
            {"name": "grafana", "ok": True, "message": "ok"},
            {"name": "alertmanager", "ok": True, "message": "ok"},
        ],
        "prometheus_url": "https://prometheus.example",
        "grafana_url": "https://grafana.example",
        "alertmanager_url": "https://alert.example",
    }
    verify_handoff = {
        "stage": "verify_release",
        "apply_status": "applied",
        "verification_status": "passed",
        "rollback_status": "not_requested",
        "artifact_path": str(tmp_path / "cluster-smoke-summary.md"),
    }

    smoke_json = tmp_path / "cluster-smoke-summary.json"
    smoke_json.write_text(json.dumps(smoke_summary), encoding="utf-8")
    verify_json = tmp_path / "verify-release.json"
    verify_json.write_text(json.dumps(verify_handoff), encoding="utf-8")

    out_md = tmp_path / "release-report.md"
    out_json = tmp_path / "release-report.json"

    subprocess.run(
        [
            sys.executable,
            str(script),
            "--output-md",
            str(out_md),
            "--output-json",
            str(out_json),
            "--smoke-summary-json",
            str(smoke_json),
            "--verify-handoff-json",
            str(verify_json),
            "--reports-ui-check-outcome",
            "success",
            "--reports-ui-url",
            "https://reports.example",
            "--environment",
            "production",
            "--namespace",
            "ns-platform-core",
            "--image-tag",
            "ticket-ai-platform-backend:latest",
        ],
        check=True,
    )

    report_md = out_md.read_text(encoding="utf-8")
    report_json = json.loads(out_json.read_text(encoding="utf-8"))

    assert "## 4. Promotion Gate Verification" in report_md
    assert "ALLOW" in report_md
    assert "Reports UI result" in report_md
    assert report_json["final_decision"] == "ALLOW"
    assert report_json["smoke"]["verdict"]["release_gate_decision"] == "ALLOW"
