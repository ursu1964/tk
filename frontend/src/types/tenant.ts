export type TenantConfig = {
  systems: string[];
  thresholds: Record<string, number>;
  allowed_actions: string[];
  advisory_context: Record<string, unknown>;
};

export type TenantSummary = {
  tenant_id: string;
  display_name: string;
  environment: string;
  status: string;
  incident_count: number;
  active_incident_count: number;
  metric_count: number;
  approval_count: number;
  action_event_count: number;
  simulation_run_count: number;
  config: TenantConfig;
};

export type TenantRead = TenantSummary & {
  notes?: string | null;
  created_at: string;
  updated_at: string;
};
