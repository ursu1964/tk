from __future__ import annotations

from app.services.deployment_rehearsal_service import DeploymentRehearsalService


def test_rollout_rehearsal_requires_canary_and_rollback_paths(monkeypatch) -> None:
    service = DeploymentRehearsalService()
    manifest = service.manifest_path.read_text(encoding="utf-8")

    monkeypatch.setattr(service, "_read_manifest", lambda: manifest)
    monkeypatch.setattr(
        service,
        "_kubectl_dry_run",
        lambda: {
            "available": False,
            "ready": False,
            "check": "kubectl unavailable",
            "output": "",
        },
    )

    result = service.get_rollout_rehearsal()

    assert result["overall_status"] == "ready"
    assert result["canary"]["ready"] is True
    assert result["rollback"]["ready"] is True
    assert result["release_gate_ready"] is True
    assert result["canary"]["checks"]
    assert result["rollback"]["checks"]
