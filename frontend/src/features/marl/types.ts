export type MarlAction = {
  action_type: string;
  target_node_id?: string | null;
  target_scope?: string | null;
  parameters?: Record<string, unknown>;
};

export type MarlShadowComparison = {
  analysis_id: string;
  scenario_id: string;
  baseline_actions: MarlAction[];
  marl_actions: MarlAction[];
  comparison: {
    baseline_count: number;
    marl_count: number;
    [key: string]: unknown;
  };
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

export type MarlTrainingRun = {
  marl_run_id: string;
  policy_version_id?: string | null;
  status: string;
  metrics?: Record<string, unknown>;
  summary?: string[];
};

export type MarlPolicyVersion = {
  id: string;
  policy_name: string;
  version: string;
  status: string;
  metrics?: Record<string, unknown>;
};

