#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from urllib import error, request


def _get_json(url: str, timeout: int = 10) -> dict:
    req = request.Request(url, headers={"Accept": "application/json"})
    with request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _check(name: str, url: str, expected: callable) -> tuple[bool, dict]:
    try:
        payload = _get_json(url)
    except (error.URLError, TimeoutError, ValueError, OSError) as exc:
        return False, {"name": name, "ok": False, "message": f"unavailable ({exc})", "url": url}

    try:
        ok = bool(expected(payload))
    except Exception as exc:  # pragma: no cover - defensive
        return False, {"name": name, "ok": False, "message": f"check failed ({exc})", "url": url}

    return ok, {"name": name, "ok": ok, "message": "ok" if ok else "not ok", "url": url}


def _build_verdict(checks: list[dict], ok: bool) -> dict:
    passed = [check for check in checks if check["ok"]]
    failed = [check for check in checks if not check["ok"]]
    reason = "all cluster checks passed" if ok else "; ".join(check["message"] for check in failed[:3]) or "one or more checks failed"
    return {
        "status": "PASS" if ok else "FAIL",
        "passed_checks": len(passed),
        "failed_checks": len(failed),
        "failed_check_names": [check["name"] for check in failed],
        "reason": reason,
        "release_gate_decision": "ALLOW" if ok else "BLOCK",
    }


def _render_markdown(verdict: dict, checks: list[dict], metadata: dict[str, str | None]) -> str:
    lines = [
        "# Cluster Smoke Verdict",
        "",
        f"- Status: **{verdict['status']}**",
        f"- Release gate decision: **{verdict['release_gate_decision']}**",
        f"- Passed checks: {verdict['passed_checks']}",
        f"- Failed checks: {verdict['failed_checks']}",
        f"- Reason: {verdict['reason']}",
        "",
        "## Checks",
    ]
    if verdict["failed_check_names"]:
        lines.append(f"- Failing checks: {', '.join(verdict['failed_check_names'])}")
    for check in checks:
        mark = "PASS" if check["ok"] else "FAIL"
        lines.append(f"- [{mark}] {check['name']}: {check['message']}")
    lines.extend(
        [
            "",
            "## Endpoints",
            f"- Backend: {metadata.get('backend_url') or 'n/a'}",
            f"- Prometheus: {metadata.get('prometheus_url') or 'n/a'}",
            f"- Grafana: {metadata.get('grafana_url') or 'n/a'}",
            f"- Alertmanager: {metadata.get('alertmanager_url') or 'n/a'}",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    backend_url = os.environ.get("DEPLOY_BACKEND_URL", "").rstrip("/")
    promotion_gate_url = os.environ.get("DEPLOY_PROMOTION_GATE_URL", "").rstrip("/") or backend_url
    prometheus_url = os.environ.get("DEPLOY_PROMETHEUS_URL", "").rstrip("/")
    grafana_url = os.environ.get("DEPLOY_GRAFANA_URL", "").rstrip("/")
    alertmanager_url = os.environ.get("DEPLOY_ALERTMANAGER_URL", "").rstrip("/")

    checks: list[dict] = []

    if not backend_url:
        checks.append({"name": "backend", "ok": False, "message": "missing DEPLOY_BACKEND_URL", "url": None})
    else:
        checks.append(_check("backend live", f"{backend_url}/health/live", lambda payload: payload.get("live") is True)[1])
        checks.append(_check("backend ready", f"{backend_url}/health/ready", lambda payload: payload.get("ready") is True)[1])
        checks.append(
            _check(
                "promotion gate",
                f"{promotion_gate_url}/health/promotion-gate",
                lambda payload: payload.get("release_gate_decision") == "ALLOW" and payload.get("ready") is True,
            )[1]
        )
        checks.append(
            _check(
                "backend observability",
                f"{backend_url}/health/observability",
                lambda payload: payload.get("ready") is True
                and payload.get("dashboard", {}).get("dashboard_ready") is True
                and payload.get("alerts", {}).get("alerts_ready") is True,
            )[1]
        )

    if not prometheus_url:
        checks.append({"name": "prometheus", "ok": False, "message": "missing DEPLOY_PROMETHEUS_URL", "url": None})
    else:
        checks.append(
            _check(
                "prometheus",
                f"{prometheus_url}/api/v1/query?query=up",
                lambda payload: payload.get("status") == "success" and bool(payload.get("data", {}).get("result", [])),
            )[1]
        )

    if not grafana_url:
        checks.append({"name": "grafana", "ok": False, "message": "missing DEPLOY_GRAFANA_URL", "url": None})
    else:
        checks.append(
            _check(
                "grafana",
                f"{grafana_url}/api/health",
                lambda payload: str(payload.get("database") or payload.get("database_status") or payload.get("message") or "").lower() in {"ok", "healthy", "available"},
            )[1]
        )

    if alertmanager_url:
        checks.append(
            _check(
                "alertmanager",
                f"{alertmanager_url}/api/v2/status",
                lambda payload: bool(payload.get("version") or payload.get("status") or payload.get("data")),
            )[1]
        )

    ok = all(check["ok"] for check in checks)
    verdict = _build_verdict(checks, ok)
    for check in checks:
        print(f"{check['name']}: {check['message']}")

    print(f"overall: {verdict['status']}")

    metadata = {
        "backend_url": backend_url,
        "promotion_gate_url": promotion_gate_url,
        "prometheus_url": prometheus_url,
        "grafana_url": grafana_url,
        "alertmanager_url": alertmanager_url or None,
    }

    summary_path = os.environ.get("SMOKE_SUMMARY_PATH")
    if summary_path:
        path = Path(summary_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(
                {
                    "overall": "ok" if ok else "not ok",
                    "verdict": verdict,
                    "checks": checks,
                    **metadata,
                },
                indent=2,
                sort_keys=True,
            ),
            encoding="utf-8",
        )

    summary_md_path = os.environ.get("SMOKE_SUMMARY_MD_PATH")
    if summary_md_path:
        path = Path(summary_md_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_render_markdown(verdict, checks, metadata), encoding="utf-8")

    step_summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary_path:
        path = Path(step_summary_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(_render_markdown(verdict, checks, metadata))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
