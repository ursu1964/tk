export type CorrelationConfidence = {
  event_id: string;
  score: number;
  level: string;
  source?: string | null;
  event_time?: string | null;
  message?: string | null;
};

export type CorrelationIncident = {
  incident_id: string;
  number: string;
  priority: number | null;
  state: string | null;
  confidence: number;
  confidence_level: string;
};

export type CorrelationEvent = {
  event_id: string;
  source: string | null;
  severity: string | null;
  message: string | null;
  event_time?: string | null;
};

export type CorrelationGraphNode = {
  id: string;
  label: string;
  kind: string;
  weight: number;
  count: number;
};

export type CorrelationGraphEdge = {
  source: string;
  target: string;
  relation: string;
};

export type CorrelationGraph = {
  nodes: CorrelationGraphNode[];
  edges: CorrelationGraphEdge[];
};

export type CorrelationItem = {
  correlation_id: string;
  entity: string | null;
  primary_incident_id: string | null;
  primary_incident_number: string | null;
  confidence: number;
  confidence_level: string;
  incident_count: number;
  event_count: number;
  latest_event_time: string | null;
  incidents: CorrelationIncident[];
  events: CorrelationEvent[];
  graph: CorrelationGraph;
  checks: string[];
};

export type CorrelationSummary = {
  total_correlations: number;
  total_incidents: number;
  total_events: number;
  average_confidence: number;
};

export type CorrelationListResponse = {
  summary: CorrelationSummary;
  items: CorrelationItem[];
};

export type IncidentCorrelationResponse = {
  incident_id: string;
  incident_number: string;
  correlation_id: string | null;
  confidence_summary: {
    average: number;
    maximum: number;
    minimum: number;
    count: number;
  };
  confidence: CorrelationConfidence[];
  related_incidents: CorrelationIncident[];
  related_events: CorrelationEvent[];
  graph: CorrelationGraph;
  checks: string[];
};
