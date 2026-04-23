import type { IncidentDetailRead, IncidentRead } from "../types/incident";
import { getApiBaseUrl } from "./base";

const API_BASE = getApiBaseUrl();

export async function listIncidents(limit = 100, offset = 0): Promise<IncidentRead[]> {
  const params = new URLSearchParams({
    limit: String(limit),
    offset: String(offset),
  });
  const response = await fetch(`${API_BASE}/incidents/?${params.toString()}`);
  if (!response.ok) {
    throw new Error(`Failed to load incidents: ${response.status}`);
  }
  return response.json() as Promise<IncidentRead[]>;
}

export async function getIncident(incidentId: string): Promise<IncidentDetailRead> {
  const response = await fetch(`${API_BASE}/incidents/${incidentId}`);
  if (!response.ok) {
    throw new Error(`Failed to load incident: ${response.status}`);
  }
  return response.json() as Promise<IncidentDetailRead>;
}
