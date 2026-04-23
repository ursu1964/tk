import type {
  AnalyticsSummary,
  AnalyticsJobStatus,
  HotspotServerItem,
  IncidentTrendItem,
  SlaBreachItem,
  ObservabilityStatus,
  MetricSeriesPoint,
  MlForecast,
} from "../types/analytics";
import { getApiBaseUrl } from "./base";

const API_BASE = getApiBaseUrl();

async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function getAnalyticsSummary(): Promise<AnalyticsSummary> {
  return fetchJson<AnalyticsSummary>("/analytics/summary");
}

export function getSlaBreaches(): Promise<SlaBreachItem[]> {
  return fetchJson<SlaBreachItem[]>("/analytics/sla-breaches");
}

export function getHotspotServers(): Promise<HotspotServerItem[]> {
  return fetchJson<HotspotServerItem[]>("/analytics/hotspot-servers");
}

export function getIncidentsOverTime(): Promise<IncidentTrendItem[]> {
  return fetchJson<IncidentTrendItem[]>("/analytics/incidents-over-time?bucket=day&limit=30");
}

export function runAnalyticsJob(): Promise<{ job_id: string }> {
  return fetchJson<{ job_id: string }>("/analytics/run", { method: "POST" });
}

export function getAnalyticsJobStatus(jobId: string): Promise<AnalyticsJobStatus> {
  return fetchJson<AnalyticsJobStatus>(`/analytics/jobs/${jobId}`);
}

export function getObservabilityStatus(): Promise<ObservabilityStatus> {
  return fetchJson<ObservabilityStatus>("/metrics/status");
}

export function getMetricSeries(metricName: string, limit = 30): Promise<{ metric_name: string; series: MetricSeriesPoint[] }> {
  return fetchJson<{ metric_name: string; series: MetricSeriesPoint[] }>(
    `/metrics/series/${encodeURIComponent(metricName)}?limit=${limit}`,
  );
}

export function getMlForecast(): Promise<MlForecast> {
  return fetchJson<MlForecast>("/ml/forecast");
}
