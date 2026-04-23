import { getApiBaseUrl } from "./base";
import type { RLTrainRequest, RLTrainResult, RLDatasetSample } from "../types/rl";

const API_BASE = getApiBaseUrl();

export async function getRLDataset(limit = 20, tenantId?: string | null): Promise<{ tenant_id: string; dataset_size: number; samples: RLDatasetSample[] }> {
  const params = new URLSearchParams({ limit: String(limit) });
  if (tenantId) params.set("tenant_id", tenantId);
  const response = await fetch(`${API_BASE}/rl/dataset?${params.toString()}`);
  if (!response.ok) {
    throw new Error("Failed to load RL dataset preview");
  }
  return response.json() as Promise<{ tenant_id: string; dataset_size: number; samples: RLDatasetSample[] }>;
}

export async function trainRL(request: RLTrainRequest): Promise<RLTrainResult> {
  const response = await fetch(`${API_BASE}/rl/train`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
  if (!response.ok) {
    throw new Error("Failed to train RL model");
  }
  return response.json() as Promise<RLTrainResult>;
}

