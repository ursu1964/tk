export type ControlActionRecord = {
  id: string;
  tenant_id: string;
  incident_id: string;
  action: string;
  mode: string;
  canary_passed: boolean;
  rollback_triggered: boolean;
  status: string;
  reward: number;
  decision: Record<string, unknown>;
  verification: Record<string, unknown>;
  result: Record<string, unknown>;
  created_at: string;
};

export type ControlStatus = {
  incident_id: string;
  latest: ControlActionRecord | null;
  history: ControlActionRecord[];
};

export type ControlExecuteRequest = {
  incident_id: string;
  action?: string | null;
  tenant_id?: string | null;
  actor?: string | null;
  note?: string | null;
  context?: Record<string, unknown>;
};
