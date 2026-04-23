export type PredictiveForecastPoint = {
  step: number;
  value: number;
  lower: number;
  upper: number;
  confidence: number;
};

export type PredictiveForecast = {
  trend: string;
  peak: number;
  mean: number;
  confidence: number;
  points: PredictiveForecastPoint[];
};

export type PredictiveScenarioCandidate = {
  scenario_code: string;
  title: string;
  recommended_action: string;
  expected_impact: string;
  risk: string;
  confidence: number;
  score: number;
};

export type PredictiveAdvisory = {
  root_incident: string;
  recommended_action: string;
  expected_impact: string;
  risk: string;
  priority_order: string[];
};

export type PredictiveInsight = {
  scenario_code: string;
  risk_score: number;
  chaos_score: number;
  predicted_load: number;
  entropy_current: number;
  entropy_forecast: number;
  classification: string;
  proactive_action: string;
  advisory_only: boolean;
  signals: string[];
  details: Record<string, unknown>;
};

export type PredictiveModelFamily = {
  family: string;
  version: string;
  summary: string;
  confidence: number;
  score: number;
  state?: string | null;
  output: Record<string, unknown>;
};

export type PredictiveModelBreakdown = {
  feature_vector: Record<string, number>;
  markov: PredictiveModelFamily;
  monte_carlo: PredictiveModelFamily;
  lstm: PredictiveModelFamily;
  chaos: PredictiveModelFamily;
  evaluation: Record<string, unknown>;
  coverage: string[];
};

export type PredictiveRunRequest = {
  incident_id: string;
  scenario_code: string;
  steps: number;
  chaos_intensity: number;
  scenario_description?: string | null;
};

export type PredictiveRun = {
  id: string;
  tenant_id: string;
  incident_id: string;
  scenario_code: string;
  steps: number;
  chaos_intensity: number;
  scenario_description: string | null;
  status: string;
  error_message: string | null;
  started_at: string | null;
  finished_at: string | null;
  execution_context: Record<string, unknown>;
  baseline_forecast: PredictiveForecast;
  forecast: PredictiveForecast;
  model_breakdown: PredictiveModelBreakdown;
  ranked_scenarios: PredictiveScenarioCandidate[];
  simulation: {
    id: string;
    scenario_code: string;
    policy_code: string | null;
    chaos_intensity: number;
    steps: number;
    initial_state: Record<string, unknown>;
    history: Record<string, unknown>[];
    metrics: Record<string, unknown>;
    comparison: Record<string, unknown>;
    created_at: string;
  };
  advisory: PredictiveAdvisory;
  anomaly_summary: {
    prediction: {
      score: number;
      level: string;
      signals: string[];
    };
    swarm: {
      conflict_score: number;
      anomaly_score: number;
      advisory_only: boolean;
      consensus: string | null;
      majority_action: string | null;
    };
    risk_level: string;
    advisory_only: boolean;
    signals: string[];
  };
  shadow_ai_plan: {
    action_id: number;
    action: string;
    root_node: string | null;
    influence_score: number;
    advisory_only: boolean;
    reason: string;
  };
  predictive_insight: PredictiveInsight;
  hybrid_reasoning: {
    mode: string;
    graph_summary: {
      dominant_node: string | null;
      dominant_kind: string | null;
      global_attention: number;
      edge_count?: number;
    };
    semantic: {
      reasoning_mode: string;
      explanation: string;
      recommended_action: string;
      alternatives: string[];
      safe_alternatives?: string[];
      business_value?: string;
      why_this_matters?: string;
      human_approval_required?: boolean;
      cmdb_source?: string;
      cmdb_context?: {
        owner_team?: string | null;
        criticality?: string | null;
        customer_facing?: boolean | null;
        blast_radius?: string | null;
        business_effect?: string | null;
        source?: string | null;
      };
      confidence: number;
      safety: {
        advisory_only: boolean;
        approval_required: boolean;
        rollback_aware: boolean;
      };
      semantic_tags: string[];
    };
    recommendation: {
      action: string;
      confidence: number;
      advisory_only: boolean;
      reason: string;
      alternatives: string[];
      safe_alternatives?: string[];
      business_value?: string;
      why_this_matters?: string;
      human_approval_required?: boolean;
      cmdb_source?: string;
      cmdb_context?: {
        owner_team?: string | null;
        criticality?: string | null;
        customer_facing?: boolean | null;
        blast_radius?: string | null;
        business_effect?: string | null;
        source?: string | null;
      };
    };
    status: string;
  };
  topology_intelligence: Record<string, unknown>;
  comparison: {
    peak_delta: number;
    mean_delta: number;
    confidence_delta: number;
    baseline_trend: string;
    scenario_trend: string;
  };
  created_at: string;
};

export type PredictiveJobStatus = {
  job_id: string;
  predictive_run_id: string;
  status: string;
  incident_id: string;
  scenario_code: string;
  steps: number;
  chaos_intensity: number;
  scenario_description: string | null;
  retry_count: number;
  error_message: string | null;
  created_at: string | null;
  queued_at: string | null;
  started_at: string | null;
  finished_at: string | null;
};
