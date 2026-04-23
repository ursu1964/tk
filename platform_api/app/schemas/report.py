from __future__ import annotations

from pydantic import BaseModel, Field


class ReportWindowRead(BaseModel):
    preset: str
    start_at: str
    end_at: str
    generated_at: str


class ExecutiveRiskSummaryRead(BaseModel):
    overall_risk: str
    growth_risk: str
    predicted_breaches: float
    recommended_staff: int
    top_hotspot_server: str | None = None
    top_hotspot_application: str | None = None
    headline: str


class OperationalBriefRead(BaseModel):
    current_posture: str
    main_risk_drivers: list[str]
    top_impacted_assets: list[str]
    near_term_expectation: str
    recommended_actions: list[str]


class ReportAnalyticsSummaryRead(BaseModel):
    total_incidents: int
    p1_count: int
    p2_count: int
    hotspot_server_count: int
    hotspot_application_count: int
    wave_count: int


class ReportForecastSummaryRead(BaseModel):
    predicted_total_incidents: float
    predicted_breaches: float
    recommended_staff: int
    growth_risk: str


class ReportLearningActionFeedbackRead(BaseModel):
    action_count: int
    success_rate: float
    recent_success_rate: float
    top_action: str | None = None
    top_action_success_rate: float
    top_action_count: int
    source: str


class ReportLearningForecastFeedbackRead(BaseModel):
    run_count: int
    consistency_score: float
    avg_peak_drift: float
    avg_mean_drift: float
    avg_confidence_drift: float
    trend_agreement_rate: float
    source: str


class ReportLearningSummaryRead(BaseModel):
    action_feedback: ReportLearningActionFeedbackRead
    forecast_feedback: ReportLearningForecastFeedbackRead
    learning_note: str


class ReportPackRead(BaseModel):
    title: str
    window: ReportWindowRead
    executive_summary: ExecutiveRiskSummaryRead
    operational_brief: OperationalBriefRead
    analytics_summary: ReportAnalyticsSummaryRead
    forecast_summary: ReportForecastSummaryRead
    learning_summary: ReportLearningSummaryRead
    recommended_actions: list[str]
    print_mode: bool


class ReportSnapshotCreateResponse(BaseModel):
    id: str
    report_name: str
    report_type: str
    generated_at: str
    generated_by: str
    summary_text: str | None = None


class ReportAuditEventRead(BaseModel):
    id: str
    event_type: str
    actor: str | None = None
    event_at: str
    note: str | None = None


class ReportQualityCheckRead(BaseModel):
    check_code: str
    severity: str
    status: str
    message: str


class ReportDiagnosticsRead(BaseModel):
    level: str
    items: list[str]


class ReportApprovalRead(BaseModel):
    state: str
    reviewer: str | None = None
    reviewed_at: str | None = None
    review_note: str | None = None


class ReportGovernanceRead(BaseModel):
    overall_quality: str
    release_ready: bool
    approval_required: bool
    audit_trail: list[ReportAuditEventRead]
    quality_checks: list[ReportQualityCheckRead]
    diagnostics: ReportDiagnosticsRead
    approval: ReportApprovalRead | None = None


class ReportPolicyDecisionRead(BaseModel):
    action: str
    allowed: bool
    reason: str
    policy_code: str | None = None


class ReportDistributionRead(BaseModel):
    state: str
    released_by: str | None = None
    released_at: str | None = None
    channel: str | None = None
    note: str | None = None


class ReportOverrideRead(BaseModel):
    id: str
    requested_action: str
    actor: str | None = None
    policy_code: str | None = None
    reason: str
    approved: bool
    requested_at: str


class ReportControlPlaneRead(BaseModel):
    role: str
    allowed_actions: list[str]
    policy_decisions: list[ReportPolicyDecisionRead]
    distribution: ReportDistributionRead | None = None
    overrides: list[ReportOverrideRead]


class ReportChannelRead(BaseModel):
    channel_code: str
    display_name: str
    enabled: bool


class ReportRecipientGroupRead(BaseModel):
    group_code: str
    display_name: str
    enabled: bool
    allowed_channels: list[str]


class ReportDeliveryLogRead(BaseModel):
    id: str
    channel_code: str
    group_code: str
    delivery_state: str
    actor: str | None = None
    attempted_at: str
    delivered_at: str | None = None
    note: str | None = None


class ReportReleaseLogRead(BaseModel):
    id: str
    actor: str | None = None
    release_state: str
    channel_codes: list[str]
    group_codes: list[str]
    released_at: str
    note: str | None = None


class ReportDeliveryPlaneRead(BaseModel):
    available_channels: list[ReportChannelRead]
    recipient_groups: list[ReportRecipientGroupRead]
    delivery_logs: list[ReportDeliveryLogRead]
    release_history: list[ReportReleaseLogRead]
    traceability_summary: list[str]


class ReportOutboundJobRead(BaseModel):
    id: str
    channel_code: str
    group_code: str | None = None
    state: str
    retry_count: int
    max_retries: int
    last_error: str | None = None
    next_retry_at: str | None = None


class ReportPublishRecordRead(BaseModel):
    id: str
    publish_target: str
    publish_url: str
    published_by: str | None = None
    published_at: str
    note: str | None = None


class NotificationTemplateRead(BaseModel):
    template_code: str
    channel_code: str
    enabled: bool


class ReportOutboundPlaneRead(BaseModel):
    outbound_jobs: list[ReportOutboundJobRead]
    publish_records: list[ReportPublishRecordRead]
    templates: list[NotificationTemplateRead]
    summary: list[str]
    executions: list[ReportDeliveryExecutionRead] = Field(default_factory=list)
    metrics: ReportDeliveryMetricsRead | None = None


class ReportDeliveryExecutionRead(BaseModel):
    id: str
    outbound_job_id: str
    provider: str
    execution_state: str
    provider_message_id: str | None = None
    duration_ms: int | None = None
    error_code: str | None = None
    error_message: str | None = None
    executed_at: str


class ReportDeliveryMetricsRead(BaseModel):
    queued_jobs: int
    delivered_jobs: int
    failed_jobs: int
    retryable_jobs: int
    terminal_failures: int
    average_duration_ms: float


class RuntimeHealthRead(BaseModel):
    live: bool
    ready: bool
    db_ok: bool
    worker_enabled: bool
    provider_ok: bool
    details: list[str]


class DeadLetterRecordRead(BaseModel):
    id: str
    outbound_job_id: str
    snapshot_id: str
    channel_code: str
    group_code: str | None = None
    reason_code: str
    error_message: str | None = None
    created_at: str


class AdminRecoveryActionRead(BaseModel):
    id: str
    outbound_job_id: str
    action_type: str
    actor: str | None = None
    note: str | None = None
    created_at: str


class DeploymentReadinessRead(BaseModel):
    overall_status: str
    checks: list[str]


class WorkerTopologyRead(BaseModel):
    environment: str
    worker_partition: str
    worker_partitions: int
    worker_id: str
    partition_strategy: str


class QueuePartitionRead(BaseModel):
    partition_key: str
    queued_jobs: int
    retryable_jobs: int
    environment: str


class EnvironmentSeparationRead(BaseModel):
    current_environment: str
    worker_environment: str
    foreign_environment_jobs: int
    safe_to_process: bool


class RunbookStepRead(BaseModel):
    step: str
    command: str
    note: str


class ScaleReadinessRead(BaseModel):
    ready: bool
    checks: list[str]


class ScalePlaneRead(BaseModel):
    worker_topology: WorkerTopologyRead
    queue_partitions: list[QueuePartitionRead]
    environment_separation: EnvironmentSeparationRead
    runbook: list[RunbookStepRead]
    readiness: ScaleReadinessRead
