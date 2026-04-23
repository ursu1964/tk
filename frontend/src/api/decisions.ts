import type { IncidentDecision } from "../types/decision";
import { getApiBaseUrl } from "./base";

const API_BASE = getApiBaseUrl();

export async function getIncidentDecision(incidentId: string): Promise<IncidentDecision> {
  const response = await fetch(`${API_BASE}/decision/${incidentId}`);
  if (!response.ok) {
    throw new Error(`Failed to load incident decision: ${response.status}`);
  }
  return response.json() as Promise<IncidentDecision>;
}

