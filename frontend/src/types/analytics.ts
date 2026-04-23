export type IncidentPressureItem = {
  priority: number | null;
  active_incident_count: number;
  weight: number;
  weighted_pressure: number;
};

export type HotspotServerItem = {
  server_id: string;
  hostname: string;
  incident_count: number;
  weighted_score: number;
};

export type IncidentTrendItem = {
  bucket_start: string;
  incident_count: number;
};

export type SlaBreachItem = {
  incident_id: string;
  number: string;
  state: string | null;
  priority: number | null;
  opened_at: string | null;
  sla_due: string | null;
  minutes_past_sla: number;
};

export type AnalyticsSummary = {
  total_open_incidents: number;
  total_sla_breaches: number;
  total_pressure: number;
  top_hotspot_server: string | null;
  incidents_last_7_buckets: IncidentTrendItem[];
  pressure_breakdown: IncidentPressureItem[];
  hotspot_servers: HotspotServerItem[];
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

export type MetricSeriesPoint = {
  timestamp: string | null;
  value: number;
  dimension: Record<string, unknown>;
};

export type ObservabilityStatus = {
  anomaly: number;
  volatility: number;
  instability: number;
  chaos: number;
  local_chaos?: number;
  live_chaos?: number;
  prometheus_ok?: boolean;
  live_metrics?: {
    cpu: number;
    memory: number;
    latency_p95: number;
    error_rate: number;
    request_rate: number;
    available: boolean;
    source: string;
  };
  active_alerts?: {
    available: boolean;
    active: number;
    firing: number;
    source: string;
  };
  pressure_series: MetricSeriesPoint[];
  breach_series: MetricSeriesPoint[];
  latest_pressure: number;
  metrics_available: string[];
  observability_context?: {
    source?: string | null;
    source_system?: string | null;
    available?: boolean;
    summary?: string | null;
    business_effect?: string | null;
    alerts?: {
      available?: boolean;
      active?: number;
      firing?: number;
      source?: string | null;
    };
    signals?: {
      anomaly?: number;
      volatility?: number;
      instability?: number;
      chaos?: number;
      latest_pressure?: number;
    };
    live_metrics?: {
      cpu: number;
      memory: number;
      latency_p95: number;
      error_rate: number;
      request_rate: number;
      available: boolean;
      source: string;
    };
  };
  topology?: {
    node_count: number;
    edge_count: number;
    graph: Record<string, string[]>;
    base_chaos: Record<string, number>;
    effective_chaos: Record<string, number>;
    critical_nodes: Array<{
      node: string;
      base_chaos: number;
      effective_chaos: number;
      kind: string;
    }>;
    system_chaos: number;
  };
  topology_intelligence?: {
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

export type ForecastPoint = {
  step: number;
  value: number;
  lower: number;
  upper: number;
  confidence: number;
};

export type MlForecast = {
  signal_code: string;
  horizon: number;
  input_series: number[];
  points: ForecastPoint[];
  trend: string;
  confidence: number;
  peak: number;
  mean: number;
};
