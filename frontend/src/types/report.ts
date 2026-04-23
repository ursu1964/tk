export type ReportWindow = {
  preset: string;
  start_at: string;
  end_at: string;
  generated_at: string;
};

export type ExecutiveRiskSummary = {
  overall_risk: string;
  growth_risk: string;
  predicted_breaches: number;
  recommended_staff: number;
  top_hotspot_server?: string | null;
  top_hotspot_application?: string | null;
  headline: string;
};

export type OperationalBrief = {
  current_posture: string;
  main_risk_drivers: string[];
  top_impacted_assets: string[];
  near_term_expectation: string;
  recommended_actions: string[];
};

export type ReportAnalyticsSummary = {
  total_incidents: number;
  p1_count: number;
  p2_count: number;
  hotspot_server_count: number;
  hotspot_application_count: number;
  wave_count: number;
};

export type ReportForecastSummary = {
  predicted_total_incidents: number;
  predicted_breaches: number;
  recommended_staff: number;
  growth_risk: string;
};

export type ReportLearningActionFeedback = {
  action_count: number;
  success_rate: number;
  recent_success_rate: number;
  top_action?: string | null;
  top_action_success_rate: number;
  top_action_count: number;
  source: string;
};

export type ReportLearningForecastFeedback = {
  run_count: number;
  consistency_score: number;
  avg_peak_drift: number;
  avg_mean_drift: number;
  avg_confidence_drift: number;
  trend_agreement_rate: number;
  source: string;
};

export type ReportLearningSummary = {
  action_feedback: ReportLearningActionFeedback;
  forecast_feedback: ReportLearningForecastFeedback;
  learning_note: string;
};

export type ReportPack = {
  title: string;
  window: ReportWindow;
  executive_summary: ExecutiveRiskSummary;
  operational_brief: OperationalBrief;
  analytics_summary: ReportAnalyticsSummary;
  forecast_summary: ReportForecastSummary;
  learning_summary: ReportLearningSummary;
  recommended_actions: string[];
  print_mode: boolean;
};

export type ReportAuditEvent = {
  id: string;
  event_type: string;
  actor?: string | null;
  event_at: string;
  note?: string | null;
};

export type ReportQualityCheck = {
  check_code: string;
  severity: string;
  status: string;
  message: string;
};

export type ReportDiagnostics = {
  level: string;
  items: string[];
};

export type ReportApproval = {
  state: string;
  reviewer?: string | null;
  reviewed_at?: string | null;
  review_note?: string | null;
};

export type ReportGovernance = {
  overall_quality: string;
  release_ready: boolean;
  approval_required: boolean;
  audit_trail: ReportAuditEvent[];
  quality_checks: ReportQualityCheck[];
  diagnostics: ReportDiagnostics;
  approval?: ReportApproval | null;
};

export type ReportPolicyDecision = {
  action: string;
  allowed: boolean;
  reason: string;
  policy_code?: string | null;
};

export type ReportDistribution = {
  state: string;
  released_by?: string | null;
  released_at?: string | null;
  channel?: string | null;
  note?: string | null;
};

export type ReportOverride = {
  id: string;
  requested_action: string;
  actor?: string | null;
  policy_code?: string | null;
  reason: string;
  approved: boolean;
  requested_at: string;
};

export type ReportControlPlane = {
  role: string;
  allowed_actions: string[];
  policy_decisions: ReportPolicyDecision[];
  distribution?: ReportDistribution | null;
  overrides: ReportOverride[];
};

export type ReportChannel = {
  channel_code: string;
  display_name: string;
  enabled: boolean;
};

export type ReportRecipientGroup = {
  group_code: string;
  display_name: string;
  enabled: boolean;
  allowed_channels: string[];
};

export type ReportDeliveryLog = {
  id: string;
  channel_code: string;
  group_code: string;
  delivery_state: string;
  actor?: string | null;
  attempted_at: string;
  delivered_at?: string | null;
  note?: string | null;
};

export type ReportReleaseLog = {
  id: string;
  actor?: string | null;
  release_state: string;
  channel_codes: string[];
  group_codes: string[];
  released_at: string;
  note?: string | null;
};

export type ReportDeliveryPlane = {
  available_channels: ReportChannel[];
  recipient_groups: ReportRecipientGroup[];
  delivery_logs: ReportDeliveryLog[];
  release_history: ReportReleaseLog[];
  traceability_summary: string[];
};

export type ReportOutboundJob = {
  id: string;
  channel_code: string;
  group_code?: string | null;
  state: string;
  retry_count: number;
  max_retries: number;
  last_error?: string | null;
  next_retry_at?: string | null;
};

export type ReportPublishRecord = {
  id: string;
  publish_target: string;
  publish_url: string;
  published_by?: string | null;
  published_at: string;
  note?: string | null;
};

export type NotificationTemplate = {
  template_code: string;
  channel_code: string;
  enabled: boolean;
};

export type ReportOutboundPlane = {
  outbound_jobs: ReportOutboundJob[];
  publish_records: ReportPublishRecord[];
  templates: NotificationTemplate[];
  summary: string[];
  executions?: ReportDeliveryExecution[];
  metrics?: ReportDeliveryMetrics;
};

export type RuntimeHealth = {
  live: boolean;
  ready: boolean;
  db_ok: boolean;
  worker_enabled: boolean;
  provider_ok: boolean;
  details: string[];
};

export type DeadLetterRecord = {
  id: string;
  outbound_job_id: string;
  snapshot_id: string;
  channel_code: string;
  group_code?: string | null;
  reason_code: string;
  error_message?: string | null;
  created_at: string;
};

export type AdminRecoveryAction = {
  id: string;
  outbound_job_id: string;
  action_type: string;
  actor?: string | null;
  note?: string | null;
  created_at: string;
};

export type DeploymentReadiness = {
  overall_status: string;
  checks: string[];
  release_gate_decision: string;
};

export type PromotionGate = {
  overall_status: string;
  ready: boolean;
  release_gate_decision: string;
  promotion_boundary: string;
  deployment_readiness: DeploymentReadiness;
  observability: ObservabilityVerification;
  production_verification: ProductionVerification;
  live_rollout_proof: LiveRolloutProof;
  shadow_status: AutonomyShadowStatus;
  checks: string[];
  blocking_checks: string[];
  release_gate_ready: boolean;
};

export type DeploymentRehearsal = {
  overall_status: string;
  ready: boolean;
  manifest_path: string;
  checks: string[];
  missing_checks: string[];
  kubectl: {
    available: boolean;
    ready: boolean;
    check: string;
    output: string;
  };
  release_gate_ready: boolean;
};

export type RolloutRehearsal = {
  overall_status: string;
  ready: boolean;
  manifest_path: string;
  checks: string[];
  missing_checks: string[];
  kubectl: {
    available: boolean;
    ready: boolean;
    check: string;
    output: string;
  };
  canary: {
    ready: boolean;
    checks: string[];
    missing_checks: string[];
    subset_ratio: number;
    expected_error_rate: number;
  };
  rollback: {
    ready: boolean;
    checks: string[];
    missing_checks: string[];
    rollback_command: string;
    expected_recovery: string;
  };
  release_gate_ready: boolean;
};

export type LiveRolloutProof = {
  overall_status: string;
  ready: boolean;
  rehearsal: RolloutRehearsal;
  smoke: {
    approved: boolean;
    error_rate: number;
    subset: string[];
    action: string;
    message: string;
  };
  rollback: {
    success: boolean;
    status: string;
    message: string;
    restored_replicas?: number;
  };
  checks: string[];
  release_gate_ready: boolean;
  release_gate_decision: string;
};

export type ProductionVerification = {
  overall_status: string;
  ready: boolean;
  deployment_readiness: DeploymentReadiness;
  runtime_health: RuntimeHealth;
  observability: ObservabilityVerification;
  checks: string[];
  release_gate_decision: string;
};

export type ObservabilityVerification = {
  overall_status: string;
  ready: boolean;
  prometheus: {
    ready: boolean;
    metrics: Record<string, unknown>;
  };
  dashboard: {
    grafana: {
      available: boolean;
      status: string;
      details: Record<string, unknown>;
      error?: string;
    };
    dashboard_ready: boolean;
    dashboard_path: string;
  };
  alerts: {
    prometheus_alerts: {
      available: boolean;
      active: number;
      firing: number;
      source: string;
    };
    alertmanager: {
      available: boolean;
      status: string;
      details: Record<string, unknown>;
      error?: string;
    };
    alerts_ready: boolean;
  };
  checks: string[];
  release_gate_ready: boolean;
};

export type SelfHealingReport = {
  overall_status: string;
  detected_issue: {
    type: string;
    severity: string;
    affected_components: string[];
  };
  fix_proposal: {
    status: string;
    target: string;
    change_description: string;
    scope: string;
    expected_effect: string;
    validation_mode: string;
    validation_notes?: string[];
    approval_required?: boolean;
    apply_status?: string;
    apply_restriction?: string;
  };
  workflow: {
    stage: string;
    status: string;
    evidence: string;
  }[];
  root_cause_analysis: {
    findings: string[];
    evidence: string[];
  };
  action_taken: {
    remediation_applied: string;
    components_affected: string[];
  };
  validation_results: {
    health_checks: string[];
    observability: string[];
    promotion_gate_result: string;
  };
  rollback: {
    executed: boolean;
    reason: string;
    result: string;
    available: boolean;
  };
  final_status: string;
  evidence_log: {
    artifacts: string[];
    report_location: string;
  };
  recommendations: string[];
};

export type EvolutionStrategy = {
  id: string;
  component: string;
  strategy_code: string;
  version: string;
  weights: Record<string, number>;
  metrics: Record<string, unknown>;
  status: string;
  score: number;
  created_at: string;
};

export type EvolutionSuggestion = {
  id: string;
  component: string;
  suggestion_code: string;
  suggestion: string;
  expected_gain: number;
  risk: string;
  status: string;
  context: Record<string, unknown>;
  created_at: string;
};

export type EvolutionState = {
  name: string;
  enabled: boolean;
  version: string;
  updated_at: string;
  note?: string | null;
};

export type EvolutionLog = {
  id: string;
  component: string;
  version_from: string;
  version_to: string;
  change: Record<string, unknown>;
  outcome: Record<string, unknown>;
  created_at: string;
};

export type EvolutionActionOutcome = {
  id: string;
  action: string;
  context: Record<string, unknown>;
  outcome: Record<string, unknown>;
  created_at: string;
};

export type EvolutionOverview = {
  states: EvolutionState[];
  strategies: EvolutionStrategy[];
  suggestions: EvolutionSuggestion[];
  logs: EvolutionLog[];
  outcomes: EvolutionActionOutcome[];
  guardrails: string[];
};

export type EvolutionEvaluateRequest = {
  scenario_code?: string;
  steps?: number;
  chaos_intensity?: number;
  exploration_rate?: number;
};

export type EvolutionKillSwitch = {
  autonomy_enabled: boolean;
  reason: string;
};

export type AutonomyMlForecastPoint = {
  step: number;
  value: number;
  lower: number;
  upper: number;
  confidence: number;
};

export type AutonomyMlForecast = {
  signal_code: string;
  horizon: number;
  input_series: number[];
  points: AutonomyMlForecastPoint[];
  trend: string;
  confidence: number;
  peak: number;
  mean: number;
};

export type AutonomyMlAnomaly = {
  score: number;
  level: string;
  signals: string[];
};

export type AutonomyMlPolicy = {
  base_thresholds: Record<string, number>;
  adjusted_thresholds: Record<string, number>;
  recommendations: string[];
};

export type AutonomyMlTuning = {
  action: string;
  base_score: number;
  tuned_score: number;
  tuning_factor: number;
  success_rate: number;
  evidence_count: number;
};

export type AutonomyMlDashboard = {
  forecast: AutonomyMlForecast;
  anomaly: AutonomyMlAnomaly;
  policy: AutonomyMlPolicy;
  tuning: AutonomyMlTuning[];
  summary: string[];
  forecast_snapshot: Record<string, unknown>;
  tuning_snapshots: Record<string, unknown>[];
};

export type AutonomyMlHistory = {
  forecast_snapshots: Record<string, unknown>[];
  tuning_snapshots: Record<string, unknown>[];
};

export type MLOpsModel = {
  id: string;
  model_name: string;
  version: string;
  status: string;
  environment: string;
  dataset_version?: string | null;
  feature_version?: string | null;
  experiment_id?: string | null;
  metrics: Record<string, unknown>;
  drift_score: number;
  created_at: string;
  promoted_at?: string | null;
  deprecated_at?: string | null;
};

export type MLOpsExperiment = {
  id: string;
  model_name: string;
  parameters: Record<string, unknown>;
  dataset_version: string;
  feature_version: string;
  metrics: Record<string, unknown>;
  created_at: string;
};

export type MLOpsBacktestPoint = {
  index: number;
  pred: number;
  actual: number;
  window: number[];
};

export type MLOpsBacktest = {
  model: MLOpsModel;
  results: MLOpsBacktestPoint[];
  metrics: Record<string, unknown>;
  report: Record<string, unknown>;
};

export type MLOpsPromotionApproval = {
  id: string;
  model_id: string;
  status: string;
  reason: string;
};

export type MLOpsApprovalItem = MLOpsPromotionApproval & {
  model_name?: string;
  version?: string;
  environment?: string;
  created_at?: string;
  context?: Record<string, unknown>;
};

export type MLOpsRollbackItem = {
  id: string;
  from_model_id: string;
  to_model_id: string;
  reason?: string;
  details?: Record<string, unknown>;
  created_at?: string;
};

export type MLOpsPromotion = {
  status: string;
  model?: MLOpsModel | null;
  approval?: MLOpsPromotionApproval | null;
  approval_id?: string | null;
  model_id?: string | null;
};

export type MLOpsRollback = {
  rollback_id: string;
  from_model_id: string;
  to_model_id: string;
  to_model: MLOpsModel;
};

export type MLOpsLineage = MLOpsModel;

export type MLOpsOverview = {
  models: MLOpsModel[];
  experiments: MLOpsExperiment[];
  approvals: MLOpsApprovalItem[];
  rollbacks: MLOpsRollbackItem[];
};

export type MarlRisk = {
  risk_score: number;
  risk_level: string;
  requires_approval: boolean;
  allowed: boolean;
};

export type MarlCandidate = {
  action: string;
  target: string;
  dependents: string[];
  before_global: number;
  after_global: number;
  before_target: number;
  after_target: number;
  pressure_before: number;
  pressure_after: number;
  sla_before: number;
  sla_after: number;
  local_gain: number;
  global_gain: number;
  reward: number;
  risk: MarlRisk;
  score: number;
  allowed: boolean;
  requires_approval: boolean;
  policy_decision: string;
};

export type MarlPolicySnapshot = {
  snapshot_id: string | null;
  version: string;
  status: string;
  weights: Record<string, number>;
  score: number;
};

export type MarlOverview = {
  mode: string;
  exploration_rate: number;
  policy: MarlPolicySnapshot;
  snapshots: MarlHistoryItem[];
  logs: Array<{
    id: string;
    component: string;
    version_from: string;
    version_to: string;
    change: Record<string, unknown>;
    outcome: Record<string, unknown>;
    created_at: string;
  }>;
  outcomes: Array<{
    id: string;
    action: string;
    context: Record<string, unknown>;
    outcome: Record<string, unknown>;
    created_at: string;
  }>;
  summary: string[];
};

export type MarlTrainingRun = {
  marl_run_id: string;
  policy_version_id: string;
  status: string;
  metrics: Record<string, unknown>;
  summary: string[];
};

export type MarlQueuedJob = {
  job_id: string;
  status: string;
};

export type MarlJobStatus = {
  id: string;
  job_type: string;
  status: string;
  priority: number;
  partition_key: string;
  environment: string;
  retry_count: number;
  error_message?: string | null;
  created_at?: string | null;
  started_at?: string | null;
  finished_at?: string | null;
};

export type MarlPolicyVersion = {
  id: string;
  policy_name: string;
  version: string;
  status: string;
  metrics: Record<string, unknown>;
};

export type MarlRecommendation = {
  id: string;
  analysis_id?: string | null;
  scenario_id?: string | null;
  policy_version_id: string;
  target_node_id: string;
  proposed_action: string;
  rationale: Record<string, unknown>;
  risk_level: string;
  status: string;
  created_at: string;
  score?: number | null;
};

export type MarlShadowComparison = {
  recommendation_id: string;
  baseline_action: string;
  marl_action: string;
  actual_outcome: Record<string, unknown>;
  comparison: Record<string, unknown>;
};

export type MarlHistoryItem = {
  id: string;
  component: string;
  strategy_code: string;
  version: string;
  weights: Record<string, number>;
  metrics: Record<string, unknown>;
  status: string;
  score: number;
  created_at: string;
};

export type MarlRunResult = {
  mode: string;
  exploration_rate: number;
  policy: MarlPolicySnapshot;
  state: {
    chaos: number;
    local_chaos: number;
    pressure: number;
    system_chaos: number;
    node_count: number;
    edge_count: number;
    prometheus_ok: boolean;
  };
  candidates: MarlCandidate[];
  selected: MarlCandidate | null;
  summary: string[];
  topology_intelligence: {
    learned_edge_weights: Record<string, number>;
    node_influence: Record<string, number>;
    best_interventions: Array<{
      node: string;
      kind: string;
      effective_chaos: number;
      learned_gain: number;
      intervention_score: number;
      observations: number;
    }>;
    graph_learning_source: string;
    causal_note: string;
  };
};

export type SimulationRunRequest = {
  scenario_code: string;
  steps: number;
  chaos_intensity: number;
};

export type SimulationRun = {
  id: string;
  scenario_code: string;
  policy_code?: string | null;
  chaos_intensity: number;
  steps: number;
  initial_state: Record<string, unknown>;
  history: Record<string, unknown>[];
  metrics: Record<string, unknown>;
  comparison: Record<string, unknown>;
  created_at: string;
};

export type SimulationCompare = {
  baseline: SimulationRun;
  policy?: SimulationRun | null;
  delta?: Record<string, unknown> | null;
};

export type SimulationPolicyTest = {
  metrics: Record<string, unknown>;
  runbook_feedback: Record<string, unknown>;
  ml_feedback: number[];
};

export type AgentMessage = {
  id: string;
  source: string;
  target?: string | null;
  message_type: string;
  payload: Record<string, unknown>;
  status: string;
  created_at: string;
};

export type AgentMemory = {
  id: string;
  context_type: string;
  data: Record<string, unknown>;
  created_at: string;
};

export type RetrievedMemory = {
  id: string;
  context_type: string;
  incident_id?: string | null;
  action?: string | Record<string, unknown> | null;
  result?: string | Record<string, unknown> | null;
  summary: string;
  score: number;
  source: string;
  topic_key?: string | null;
  success?: boolean | null;
  match_type?: "semantic" | "heuristic" | null;
  embedding_model?: string | null;
  embedding_version?: string | null;
  embedding_kind?: string | null;
  freshness?: number;
  age_hours?: number;
  created_at?: string | null;
  match_reasons: string[];
  data?: Record<string, unknown>;
};

export type AgentApproval = {
  id: string;
  action: string;
  risk: string;
  status: string;
  reason: string;
  created_at: string;
};

export type AgentRoleSummary = {
  role: string;
  agent: string;
  responsibility: string;
  talks_to: string[];
  receives_from: string[];
  status: string;
  message_count: number;
  last_message_type?: string | null;
  last_message_at?: string | null;
  speaking_now?: string | null;
  heartbeat_status?: string | null;
  heartbeat_at?: string | null;
  heartbeat_note?: string | null;
  anchors: Record<string, string>;
};

export type AgentSignal = {
  source: string;
  target?: string | null;
  message_type: string;
  status: string;
  created_at: string;
  anchors: Record<string, string>;
};

export type AgentDashboard = {
  agents: AgentRoleSummary[];
  active_agent_count: number;
  total_agent_count: number;
  speaking_now?: AgentSignal | null;
  heartbeats: {
    id: string;
    role: string;
    agent: string;
    status: string;
    message_type?: string | null;
    note?: string | null;
    anchors: Record<string, string>;
    observed_at: string;
  }[];
  analysis_links: string[];
  messages: AgentMessage[];
  memory: AgentMemory[];
  pending_approvals: AgentApproval[];
};

export type AutonomyContext = {
  environment: string;
  zone: string;
  pressure: number;
  chaos_score: number;
  instability: number;
  cmdb_context?: {
    source?: string | null;
    owner_team?: string | null;
    tier?: string | null;
    environment?: string | null;
    customer_facing?: boolean | null;
    criticality?: string | null;
    dependency_count?: number | null;
    blast_radius?: string | null;
    business_effect?: string | null;
  } | null;
  observability_context?: {
    source?: string | null;
    source_system?: string | null;
    summary?: string | null;
    business_effect?: string | null;
    available?: boolean | null;
  } | null;
  retrieved_memories?: RetrievedMemory[];
  total_open_incidents: number;
  total_sla_breaches: number;
  worker_enabled: boolean;
  provider_ok: boolean;
  ready: boolean;
  signals: string[];
  summary: string;
  runbook_hint: string;
};

export type AutonomyDecision = {
  action: string;
  label: string;
  type: string;
  risk: string;
  rollback_capable: boolean;
  status: string;
  rank?: number | null;
  score?: number | null;
  policy_result?: string | boolean | null;
  reason: string;
};

export type AutonomyApprovalRequest = {
  id: string;
  action: string;
  risk: string;
  status: string;
  reason: string;
  decided_by?: string | null;
  decision_note?: string | null;
  created_at: string;
  decided_at?: string | null;
  context: Record<string, unknown>;
};

export type AutonomyActionEvent = {
  id: string;
  action: string;
  risk: string;
  result_state: string;
  policy_result?: string | null;
  actor?: string | null;
  created_at: string;
  note?: string | null;
  details: Record<string, unknown>;
};

export type AutonomyShadowDecision = {
  id: string;
  tenant_id: string;
  incident_id: string;
  action: string;
  decision_kind: string;
  mode: string;
  status: string;
  rank: number;
  score: number;
  confidence: number;
  policy_result?: string | null;
  approval_required: boolean;
  advisory_only: boolean;
  reason: string;
  context: Record<string, unknown>;
  decision: Record<string, unknown>;
  created_at: string;
};

export type AutonomyDashboard = {
  context: AutonomyContext;
  decisions: AutonomyDecision[];
  pending_approvals: AutonomyApprovalRequest[];
  summary: string[];
  executed: AutonomyActionEvent[];
  blocked: AutonomyActionEvent[];
};

export type AutonomyHistory = {
  approvals: AutonomyApprovalRequest[];
  events: AutonomyActionEvent[];
};

export type AutonomyShadowStatus = {
  shadow_mode: boolean;
  window_days: number;
  decision_count: number;
  approved_count: number;
  requires_approval_count: number;
  blocked_count: number;
  average_confidence: number;
  approval_rate: number;
  block_rate: number;
  advisory_rate: number;
  release_gate_ready: boolean;
  gate_status: string;
  gate_reason: string;
  thresholds: Record<string, unknown>;
  recent_decisions: AutonomyShadowDecision[];
};

export type ActionCenterAnalysisRequest = {
  analysis_id?: string | null;
  incident_id?: string | null;
  scenario_id?: string | null;
  workspace_id?: string | null;
  workflow_id?: string | null;
  zone?: string;
  pressure?: number | null;
  chaos_score?: number | null;
  instability?: number | null;
  signals?: string[];
  summary?: string | null;
  text?: string | null;
  trace_context?: Record<string, unknown>;
};

export type ActionCenterAnalysis = {
  analysis_id: string;
  dashboard: AutonomyDashboard;
  selected_action: string | null;
  trace: Record<string, unknown>;
};

export type AgentExecutionRequest = {
  action: string;
  analysis_id?: string | null;
  advisory_id?: string | null;
  action_id?: string | null;
  incident_id?: string | null;
  approved?: boolean;
  actor?: string | null;
  note?: string | null;
  context?: Record<string, unknown>;
  notify_slack?: boolean;
};

export type AgentExecutionResult = {
  action_id: string;
  execution_id: string;
  analysis_id?: string | null;
  advisory_id?: string | null;
  incident_id?: string | null;
  action: string;
  status: string;
  verification: Record<string, unknown>;
  result: Record<string, unknown>;
  slack_dispatch: Record<string, unknown>;
  trace: Record<string, unknown>;
};

export type AgentRollbackRequest = {
  action_id: string;
  execution_id: string;
  action?: string | null;
  analysis_id?: string | null;
  advisory_id?: string | null;
  incident_id?: string | null;
  actor?: string | null;
  reason?: string | null;
  context?: Record<string, unknown>;
  notify_slack?: boolean;
};

export type AgentRollbackResult = {
  action_id: string;
  execution_id: string;
  action?: string | null;
  analysis_id?: string | null;
  advisory_id?: string | null;
  incident_id?: string | null;
  status: string;
  verification: Record<string, unknown>;
  result: Record<string, unknown>;
  trace: Record<string, unknown>;
  slack_dispatch: Record<string, unknown>;
};

export type AlertFlowRequest = ActionCenterAnalysisRequest & {
  action?: string | null;
  approved?: boolean;
  actor?: string | null;
  note?: string | null;
  notify_slack?: boolean;
};

export type AlertFlowResult = {
  analysis: ActionCenterAnalysis;
  execution: AgentExecutionResult | null;
};

export type WorkerTopology = {
  environment: string;
  worker_partition: string;
  worker_partitions: number;
  worker_id: string;
  partition_strategy: string;
};

export type QueuePartition = {
  partition_key: string;
  queued_jobs: number;
  retryable_jobs: number;
  environment: string;
};

export type EnvironmentSeparation = {
  current_environment: string;
  worker_environment: string;
  foreign_environment_jobs: number;
  safe_to_process: boolean;
};

export type RunbookStep = {
  step: string;
  command: string;
  note: string;
};

export type ScaleReadiness = {
  ready: boolean;
  checks: string[];
};

export type ScalePlane = {
  worker_topology: WorkerTopology;
  queue_partitions: QueuePartition[];
  environment_separation: EnvironmentSeparation;
  runbook: RunbookStep[];
  readiness: ScaleReadiness;
};

export type AnalyticsJobStatus = {
  id?: string;
  job_type?: string;
  status: string;
  priority?: number;
  partition_key?: string | null;
  environment?: string | null;
  retry_count?: number;
  error_message?: string | null;
  created_at?: string | null;
  started_at?: string | null;
  finished_at?: string | null;
};

export type ReportDeliveryExecution = {
  id: string;
  outbound_job_id: string;
  provider: string;
  execution_state: string;
  provider_message_id?: string | null;
  duration_ms?: number | null;
  error_code?: string | null;
  error_message?: string | null;
  executed_at: string;
};

export type ReportDeliveryMetrics = {
  queued_jobs: number;
  delivered_jobs: number;
  failed_jobs: number;
  retryable_jobs: number;
  terminal_failures: number;
  average_duration_ms: number;
};
