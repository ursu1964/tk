import { getApiBaseUrl } from "./base";

const API_BASE = getApiBaseUrl();

export type EventStreamItem = {
  id: string;
  event_id: string;
  event_type: string;
  timestamp: string;
  environment: string;
  anchors: Record<string, unknown>;
  status: string;
  metadata: Record<string, unknown>;
  data: Record<string, unknown>;
  created_at: string;
};

export async function getEventStream(limit = 25): Promise<EventStreamItem[]> {
  const response = await fetch(`${API_BASE}/events/stream?limit=${limit}`);
  if (!response.ok) {
    throw new Error(`Failed to load event stream: ${response.status}`);
  }
  return response.json() as Promise<EventStreamItem[]>;
}

export async function getEventCatalog(scope = "core"): Promise<Record<string, string[]>> {
  const response = await fetch(`${API_BASE}/events/catalog?scope=${encodeURIComponent(scope)}`);
  if (!response.ok) {
    throw new Error(`Failed to load event catalog: ${response.status}`);
  }
  return response.json() as Promise<Record<string, string[]>>;
}
