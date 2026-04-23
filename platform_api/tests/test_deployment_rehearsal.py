from __future__ import annotations

from app.services.deployment_rehearsal_service import DeploymentRehearsalService


def test_deployment_rehearsal_validates_manifest_shape(monkeypatch) -> None:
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

    result = service.get_rehearsal()

    assert result["overall_status"] == "ready"
    assert result["ready"] is True
    assert result["release_gate_ready"] is True
    assert "platform core namespace present" in result["checks"]
    assert "kubectl unavailable" in result["checks"]
    assert result["missing_checks"] == []
