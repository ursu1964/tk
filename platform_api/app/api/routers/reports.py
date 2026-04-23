from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.core.auth import get_current_principal
from app.domain.reporting.role_action_gate import can_perform
from app.repositories.analytics_repository import AnalyticsRepository
from app.repositories.report_snapshot_repository import ReportSnapshotRepository
from app.schemas.reports import (
    AnalyticsSummaryReport,
    ReportSnapshotCreateResponse,
    ReportSnapshotListItem,
    ReportSnapshotRead,
)
from app.schemas.release_evidence import EvidenceArtifactRead, ReleaseEvidenceIndexRead, ReleaseEvidenceIndexRequest
from app.schemas.report import (
    NotificationTemplateRead,
    ReportControlPlaneRead,
    ReportDeliveryLogRead,
    ReportDeliveryPlaneRead,
    ReportOutboundJobRead,
    ReportOutboundPlaneRead,
    ReportGovernanceRead,
    ReportPackRead,
)
from app.services.report_control_plane_service import ReportControlPlaneService
from app.services.report_delivery_service import ReportDeliveryService
from app.services.report_outbound_service import ReportOutboundService
from app.services.scale_service import ScaleService
from app.services.runtime_recovery_service import RuntimeRecoveryService
from app.services.report_service import ReportService
from app.services.report_governance_service import ReportGovernanceService
from app.services.reporting_service import ReportingService

router = APIRouter(prefix="/reports", tags=["reports"])


def _required_release_sections() -> list[str]:
    return [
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


def _has_value(value: object | None) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return value.strip() != "" and value.strip().lower() != "n/a"
    if isinstance(value, dict):
        return bool(value)
    if isinstance(value, list):
        return bool(value)
    return True


@router.post("/evidence-index", response_model=ReleaseEvidenceIndexRead)
def validate_release_evidence(
    payload: ReleaseEvidenceIndexRequest,
) -> ReleaseEvidenceIndexRead:
    required_artifacts = payload.required_artifacts or [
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

    artifacts: list[EvidenceArtifactRead] = []
    missing: list[str] = []
    warnings: list[str] = []
    for name in required_artifacts:
        path = payload.artifacts.get(name)
        present = bool(path and str(path).strip() and str(path).strip().lower() != "n/a")
        if not present:
            missing.append(name)
        artifacts.append(
            EvidenceArtifactRead(
                name=name,
                path=path,
                present=present,
                required=True,
                status="PASS" if present else "FAIL",
            )
        )

    report = payload.report or {}
    metadata = report.get("metadata") if isinstance(report, dict) else {}
    if not metadata:
        warnings.append("report.metadata is missing")
    else:
        for key in ("environment", "namespace", "image_tag", "deploy_workflow_run", "verify_workflow_run", "rollback_workflow_run"):
            value = metadata.get(key)
            if not value or str(value).strip().lower() == "n/a":
                warnings.append(f"report.metadata.{key} is missing")

    smoke = report.get("smoke") if isinstance(report, dict) else {}
    verdict = (smoke or {}).get("verdict") if isinstance(smoke, dict) else {}
    smoke_decision = verdict.get("release_gate_decision") if isinstance(verdict, dict) else None
    final_decision = report.get("final_decision") if isinstance(report, dict) else None
    verdict_ok = smoke_decision == "ALLOW" and (not payload.require_allow or final_decision == "ALLOW")
    if smoke_decision != "ALLOW":
        warnings.append(f"smoke decision is {smoke_decision or 'n/a'}")
    if payload.require_allow and final_decision != "ALLOW":
        warnings.append(f"final decision is {final_decision or 'n/a'}")

    markdown = payload.markdown or ""
    sections = [section for section in _required_release_sections() if section in markdown]
    for section in _required_release_sections():
        if section not in sections:
            missing.append(section)

    report_deploy = report.get("deploy") if isinstance(report, dict) else {}
    if not _has_value(report_deploy):
        missing.append("report.deploy")
    else:
        for key in ("deployment_readiness", "deployment_rehearsal", "rollout_rehearsal"):
            if not _has_value(report_deploy.get(key)):  # type: ignore[union-attr]
                missing.append(f"report.deploy.{key}")

    report_verify = report.get("verify") if isinstance(report, dict) else {}
    if not _has_value(report_verify):
        missing.append("report.verify")
    else:
        for key in ("runtime_health", "observability_verification", "production_verification", "promotion_gate"):
            if not _has_value(report_verify.get(key)):  # type: ignore[union-attr]
                missing.append(f"report.verify.{key}")

    report_approval = report.get("approval") if isinstance(report, dict) else {}
    if not _has_value(report_approval):
        missing.append("report.approval")
    elif not _has_value(report_approval.get("release_gate_decision")):  # type: ignore[union-attr]
        missing.append("report.approval.release_gate_decision")

    report_rollback = report.get("rollback") if isinstance(report, dict) else {}
    if not _has_value(report_rollback):
        missing.append("report.rollback")
    else:
        for key in ("rollback_status", "artifact_path"):
            if not _has_value(report_rollback.get(key)):  # type: ignore[union-attr]
                missing.append(f"report.rollback.{key}")

    report_shadow = report.get("shadow") if isinstance(report, dict) else {}
    if not _has_value(report_shadow):
        missing.append("report.shadow")
    elif not _has_value(report_shadow.get("window_complete")):  # type: ignore[union-attr]
        missing.append("report.shadow.window_complete")

    complete = not missing and verdict_ok
    summary = "Release evidence is complete" if complete else "Release evidence is incomplete"
    return ReleaseEvidenceIndexRead(
        complete=complete,
        verdict_ok=verdict_ok,
        missing=missing,
        warnings=warnings,
        artifacts=artifacts,
        sections=sections,
        summary=summary,
    )


@router.get("/preview", response_model=ReportPackRead)
def get_report_preview(
    preset: str | None = Query(default="7d"),
    start_at: str | None = Query(default=None),
    end_at: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ReportPackRead:
    service = ReportingService(db)
    return ReportPackRead.model_validate(
        service.build_report(preset=preset, start_at=start_at, end_at=end_at, print_mode=False)
    )


@router.get("/print-pack", response_model=ReportPackRead)
def get_print_pack(
    preset: str | None = Query(default="7d"),
    start_at: str | None = Query(default=None),
    end_at: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ReportPackRead:
    service = ReportingService(db)
    return ReportPackRead.model_validate(
        service.build_report(preset=preset, start_at=start_at, end_at=end_at, print_mode=True)
    )


@router.post("/snapshots/report-pack", response_model=ReportSnapshotCreateResponse)
def create_report_pack_snapshot(
    preset: str | None = Query(default="7d"),
    start_at: str | None = Query(default=None),
    end_at: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ReportSnapshotCreateResponse:
    snapshot_repo = ReportSnapshotRepository(db)
    service = ReportingService(db, snapshot_repo)
    snapshot = service.create_report_pack_snapshot(
        preset=preset,
        start_at=start_at,
        end_at=end_at,
        generated_by="local_api",
    )

    governance = ReportGovernanceService(db)
    governance.initialize_governance_for_snapshot(snapshot.id)

    return ReportSnapshotCreateResponse(
        id=snapshot.id,
        report_name=snapshot.report_name,
        report_type=snapshot.report_type,
        generated_at=snapshot.generated_at,
        generated_by=snapshot.generated_by,
        summary_text=snapshot.summary_text,
    )


@router.get("/snapshots/{snapshot_id}/governance", response_model=ReportGovernanceRead)
def get_report_governance(
    snapshot_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> ReportGovernanceRead:
    service = ReportGovernanceService(db)
    result = service.get_governance(snapshot_id)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Snapshot not found")
    return ReportGovernanceRead.model_validate(result)


@router.post("/snapshots/{snapshot_id}/governance/init", response_model=ReportGovernanceRead)
def init_report_governance(
    snapshot_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> ReportGovernanceRead:
    service = ReportGovernanceService(db)
    result = service.initialize_governance_for_snapshot(snapshot_id)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Snapshot not found")
    return ReportGovernanceRead.model_validate(result)


@router.post("/snapshots/{snapshot_id}/approval", response_model=ReportGovernanceRead)
def set_report_approval(
    snapshot_id: uuid.UUID,
    state: str = Query(...),
    reviewer: str | None = Query(default="local-reviewer"),
    review_note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ReportGovernanceRead:
    service = ReportGovernanceService(db)
    result = service.set_approval_state(
        snapshot_id=snapshot_id,
        state=state,
        reviewer=reviewer,
        review_note=review_note,
    )
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval record not found")
    return ReportGovernanceRead.model_validate(result)


@router.get("/snapshots/{snapshot_id}/control-plane", response_model=ReportControlPlaneRead)
def get_report_control_plane(
    snapshot_id: uuid.UUID,
    principal=Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> ReportControlPlaneRead:
    service = ReportControlPlaneService(db)
    result = service.get_control_plane(snapshot_id=snapshot_id, role=principal.role)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Snapshot not found")
    return ReportControlPlaneRead.model_validate(result)


@router.post("/snapshots/{snapshot_id}/release", response_model=ReportControlPlaneRead)
def release_report_snapshot(
    snapshot_id: uuid.UUID,
    principal=Depends(get_current_principal),
    actor: str | None = Query(default="local-manager"),
    channel: str | None = Query(default="internal"),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ReportControlPlaneRead:
    role = principal.role
    if not can_perform(role, "release"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Role cannot release snapshots")
    service = ReportControlPlaneService(db)
    result = service.request_release(
        snapshot_id=snapshot_id,
        role=role,
        actor=actor,
        channel=channel,
        note=note,
    )
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Snapshot not found")
    return ReportControlPlaneRead.model_validate(result)


@router.post("/snapshots/{snapshot_id}/override", response_model=ReportControlPlaneRead)
def request_report_override(
    snapshot_id: uuid.UUID,
    principal=Depends(get_current_principal),
    actor: str | None = Query(default="local-manager"),
    requested_action: str = Query(...),
    policy_code: str | None = Query(default=None),
    reason: str = Query(...),
    approved: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> ReportControlPlaneRead:
    role = principal.role
    if not can_perform(role, "request_override"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Role cannot request overrides")
    service = ReportControlPlaneService(db)
    result = service.request_override(
        snapshot_id=snapshot_id,
        role=role,
        actor=actor,
        requested_action=requested_action,
        policy_code=policy_code,
        reason=reason,
        approved=approved,
    )
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Snapshot not found")
    return ReportControlPlaneRead.model_validate(result)


@router.get("/snapshots/{snapshot_id}/delivery-plane", response_model=ReportDeliveryPlaneRead)
def get_report_delivery_plane(
    snapshot_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> ReportDeliveryPlaneRead:
    service = ReportDeliveryService(db)
    result = service.get_delivery_plane(snapshot_id)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Snapshot not found")
    return ReportDeliveryPlaneRead.model_validate(result)


@router.post("/snapshots/{snapshot_id}/deliver", response_model=ReportDeliveryPlaneRead)
def deliver_report_snapshot(
    snapshot_id: uuid.UUID,
    actor: str | None = Query(default="local-manager"),
    channel_codes: str = Query(...),
    group_codes: str = Query(...),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ReportDeliveryPlaneRead:
    service = ReportDeliveryService(db)
    result = service.release_to_targets(
        snapshot_id=snapshot_id,
        actor=actor,
        channel_codes=[item.strip() for item in channel_codes.split(",") if item.strip()],
        group_codes=[item.strip() for item in group_codes.split(",") if item.strip()],
        note=note,
    )
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Snapshot not found")
    return ReportDeliveryPlaneRead.model_validate(result)


@router.post("/delivery-logs/{delivery_log_id}/outcome")
def set_delivery_outcome(
    delivery_log_id: uuid.UUID,
    outcome: str = Query(...),
    actor: str | None = Query(default="delivery-system"),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict:
    service = ReportDeliveryService(db)
    result = service.mark_delivery_outcome(
        delivery_log_id=delivery_log_id,
        outcome=outcome,
        actor=actor,
        note=note,
    )
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivery log not found")
    return result


@router.get("/snapshots/{snapshot_id}/outbound-plane", response_model=ReportOutboundPlaneRead)
def get_report_outbound_plane(
    snapshot_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> ReportOutboundPlaneRead:
    service = ReportOutboundService(db)
    result = service.get_outbound_plane(snapshot_id)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Snapshot not found")
    return ReportOutboundPlaneRead.model_validate(result)


@router.get("/snapshots/{snapshot_id}/outbound-metrics")
def get_report_outbound_metrics(
    snapshot_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    service = ReportOutboundService(db)
    result = service.get_outbound_plane(snapshot_id)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Snapshot not found")
    return {
        "metrics": result.get("metrics", {}),
        "executions": result.get("executions", []),
    }


@router.get("/dead-letters")
def list_dead_letters(db: Session = Depends(get_db)):
    service = RuntimeRecoveryService(db)
    return service.list_dead_letters()


@router.post("/outbound-jobs/{outbound_job_id}/recovery")
def apply_recovery_action(
    outbound_job_id: uuid.UUID,
    action_type: str = Query(...),
    actor: str | None = Query(default="admin-user"),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    service = RuntimeRecoveryService(db)
    result = service.apply_action(
        outbound_job_id=outbound_job_id,
        action_type=action_type,
        actor=actor,
        note=note,
    )
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Outbound job not found")
    return result


@router.get("/scale-plane")
def get_scale_plane(db: Session = Depends(get_db)):
    service = ScaleService(db)
    return service.get_scale_plane()


@router.post("/snapshots/{snapshot_id}/queue-email", response_model=ReportOutboundPlaneRead)
def queue_report_email(
    snapshot_id: uuid.UUID,
    group_code: str = Query(...),
    actor: str | None = Query(default="local-operator"),
    db: Session = Depends(get_db),
) -> ReportOutboundPlaneRead:
    service = ReportOutboundService(db)
    result = service.queue_email_job(
        snapshot_id=snapshot_id,
        group_code=group_code,
        actor=actor,
    )
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Snapshot not found")
    return ReportOutboundPlaneRead.model_validate(result)


@router.post("/outbound-jobs/{job_id}/send-email", response_model=dict)
def send_report_email(
    job_id: uuid.UUID,
    recipients: str = Query(...),
    db: Session = Depends(get_db),
) -> dict:
    service = ReportOutboundService(db)
    result = service.process_email_job(
        job_id=job_id,
        recipients=[item.strip() for item in recipients.split(",") if item.strip()],
    )
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Outbound job not found")
    return result


@router.post("/snapshots/{snapshot_id}/publish-portal", response_model=ReportOutboundPlaneRead)
def publish_report_to_portal(
    snapshot_id: uuid.UUID,
    actor: str | None = Query(default="local-operator"),
    note: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ReportOutboundPlaneRead:
    service = ReportOutboundService(db)
    result = service.publish_to_portal(
        snapshot_id=snapshot_id,
        actor=actor,
        note=note,
    )
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Snapshot not found")
    return ReportOutboundPlaneRead.model_validate(result)


@router.get("/preview/analytics-summary", response_model=AnalyticsSummaryReport)
def preview_analytics_summary_report(
    db: Session = Depends(get_db),
) -> AnalyticsSummaryReport:
    analytics_repo = AnalyticsRepository(db)
    report_service = ReportService(analytics_repo)
    result = report_service.build_analytics_summary_report()
    return AnalyticsSummaryReport(**result)


@router.post("/snapshots/analytics-summary", response_model=ReportSnapshotCreateResponse)
def create_analytics_summary_snapshot(
    db: Session = Depends(get_db),
) -> ReportSnapshotCreateResponse:
    analytics_repo = AnalyticsRepository(db)
    snapshot_repo = ReportSnapshotRepository(db)
    report_service = ReportService(analytics_repo, snapshot_repo)

    snapshot = report_service.create_analytics_summary_snapshot(generated_by="local_api")

    return ReportSnapshotCreateResponse(
        id=snapshot.id,
        report_name=snapshot.report_name,
        report_type=snapshot.report_type,
        generated_at=snapshot.generated_at,
        generated_by=snapshot.generated_by,
        summary_text=snapshot.summary_text,
    )


@router.get("/snapshots", response_model=list[ReportSnapshotListItem])
def list_report_snapshots(
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[ReportSnapshotListItem]:
    repo = ReportSnapshotRepository(db)
    rows = repo.list_snapshots(limit=limit, offset=offset)
    return [
        ReportSnapshotListItem(
            id=row.id,
            report_name=row.report_name,
            report_type=row.report_type,
            generated_at=row.generated_at,
            generated_by=row.generated_by,
            summary_text=row.summary_text,
        )
        for row in rows
    ]


@router.get("/snapshots/{snapshot_id}", response_model=ReportSnapshotRead)
def get_report_snapshot(
    snapshot_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> ReportSnapshotRead:
    repo = ReportSnapshotRepository(db)
    row = repo.get_by_id(snapshot_id)

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report snapshot not found",
        )

    return ReportSnapshotRead(
        id=row.id,
        report_name=row.report_name,
        report_type=row.report_type,
        generated_at=row.generated_at,
        generated_by=row.generated_by,
        summary_text=row.summary_text,
        payload=row.payload,
    )
