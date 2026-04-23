import type { CmdbContext } from "./cmdb";
import type { TicketingContext } from "./ticketing";

export type IncidentRead = {
  sys_id: string;
  number: string;
  category: string | null;
  subcategory: string | null;
  cmdb_ci: string | null;
  business_service: string | null;
  service_offering: string | null;
  assignment_group: string | null;
  assigned_to: string | null;
  state: string | null;
  incident_state: string | null;
  active: boolean;
  reopen_count: number;
  impact: number | null;
  urgency: number | null;
  priority: number | null;
  short_description: string | null;
  description: string | null;
  opened_at: string | null;
  resolved_at: string | null;
  closed_at: string | null;
  due_date: string | null;
  sla_due: string | null;
  close_code: string | null;
  close_notes: string | null;
  correlation_id: string | null;
  correlation_display: string | null;
  u_alert_id: string | null;
  u_source_system: string | null;
  sys_created_on: string | null;
  sys_created_by: string | null;
  sys_updated_on: string | null;
  sys_updated_by: string | null;
};

export type IncidentSla = {
  status: string;
  opened_at?: string | null;
  sla_due?: string | null;
  resolved_at?: string | null;
  closed_at?: string | null;
};

export type IncidentBreachRisk = {
  score: number;
  label: string;
};

export type IncidentCorrelationConfidence = {
  event_id: string;
  score: number;
  level: string;
  source?: string | null;
  event_time?: string | null;
  message?: string | null;
};

export type IncidentRelatedServer = {
  id: string;
  hostname: string;
  ip_address: string | null;
  environment: string | null;
};

export type IncidentRelatedApplication = {
  id: string;
  name: string;
  tier: string | null;
  owner: string | null;
};

export type IncidentRelatedEvent = {
  id: string;
  event_time: string | null;
  source: string | null;
  severity: string | null;
  message: string | null;
  correlation_id: string | null;
};

export type IncidentExecutionContext = {
  incident_id: string;
  correlation_id: string | null;
  cmdb_ci: string | null;
  priority: number | null;
  environment: string | null;
  related_servers: string[];
  related_applications: string[];
  related_events: string[];
};

export type IncidentDetailRead = IncidentRead & {
  sla?: IncidentSla | null;
  breach_risk?: IncidentBreachRisk | null;
  correlation_confidence: IncidentCorrelationConfidence[];
  cmdb_context?: CmdbContext | null;
  ticketing_context?: TicketingContext | null;
  related_servers: IncidentRelatedServer[];
  related_applications: IncidentRelatedApplication[];
  related_events: IncidentRelatedEvent[];
  business_duration: number | null;
  calendar_duration: number | null;
  parent_incident: string | null;
  problem_id: string | null;
  change_request: string | null;
  caused_by: string | null;
  related_records: string | null;
  work_notes: string | null;
  comments: string | null;
  execution_context?: IncidentExecutionContext | null;
};
