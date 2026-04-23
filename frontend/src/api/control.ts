import { getApiBaseUrl } from "./base";
import type { ControlActionRecord, ControlExecuteRequest, ControlStatus } from "../types/control";

const API_BASE = getApiBaseUrl();

export async function getControlStatus(incidentId: string): Promise<ControlStatus> {
  const response = await fetch(`${API_BASE}/control/status/${encodeURIComponent(incidentId)}`);
  if (!response.ok) {
    throw new Error(`Failed to load control status: ${response.status}`);
  }
  return response.json() as Promise<ControlStatus>;
}

export async function getControlHistory(incidentId: string, limit = 20): Promise<ControlActionRecord[]> {
  const response = await fetch(`${API_BASE}/control/history/${encodeURIComponent(incidentId)}?limit=${encodeURIComponent(String(limit))}`);
  if (!response.ok) {
    throw new Error(`Failed to load control history: ${response.status}`);
  }
  return response.json() as Promise<ControlActionRecord[]>;
}

export async function executeControlAction(payload: ControlExecuteRequest): Promise<ControlActionRecord> {
  const response = await fetch(`${API_BASE}/control/execute`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error(`Failed to execute control action: ${response.status}`);
  }
  return response.json() as Promise<ControlActionRecord>;
}
