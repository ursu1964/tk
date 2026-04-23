export type DecisionPolicy = {
  policy_id: string;
  decision: string;
  severity: string;
  enforcement_mode: string;
  reason: string;
  rules_applied: Array<Record<string, string>>;
};

export type DecisionRecord = {
  id: string;
  incident_id: string;
  tenant_id: string;
  action: string;
  confidence: number;
  model: string;
  status: string;
  reason: string | null;
  alternatives: string[];
  policy: DecisionPolicy | null;
  inputs: Record<string, unknown>;
  output: Record<string, unknown>;
  trace_id: string | null;
  correlation_id: string | null;
  created_at: string;
};

export type DecisionAuditEvent = {
  id: string;
  incident_id: string;
  event_type: string;
  payload: Record<string, unknown>;
  correlation_id: string | null;
  trace_id: string | null;
  created_at: string;
};

export type IncidentDecision = {
  incident_id: string;
  recommended_action: string;
  confidence: number;
  reason: string;
  model: string;
  status: string;
  advisory_only: boolean;
  approval_required: boolean;
  alternatives: string[];
  policy: DecisionPolicy | null;
  decision: Record<string, unknown>;
  execution_context: Record<string, unknown>;
  plan: Record<string, unknown>;
  record: DecisionRecord | null;
  audit_event: DecisionAuditEvent | null;
};

