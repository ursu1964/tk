import { getApiBaseUrl } from "./base";
import type { CorrelationListResponse, IncidentCorrelationResponse } from "../types/correlations";

const API_BASE = getApiBaseUrl();

async function fetchJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function getCorrelations(params?: {
  limit?: number;
  confidence_min?: number;
  entity?: string;
  start_at?: string;
  end_at?: string;
}): Promise<CorrelationListResponse> {
  const search = new URLSearchParams();
  if (params?.limit != null) search.set("limit", String(params.limit));
  if (params?.confidence_min != null) search.set("confidence_min", String(params.confidence_min));
  if (params?.entity) search.set("entity", params.entity);
  if (params?.start_at) search.set("start_at", params.start_at);
  if (params?.end_at) search.set("end_at", params.end_at);
  return fetchJson<CorrelationListResponse>(`/correlations${search.toString() ? `?${search.toString()}` : ""}`);
}

export function getIncidentCorrelations(incidentId: string): Promise<IncidentCorrelationResponse> {
  return fetchJson<IncidentCorrelationResponse>(`/correlations/incidents/${encodeURIComponent(incidentId)}`);
}
