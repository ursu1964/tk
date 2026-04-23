import { getApiBaseUrl } from "./base";
import type { GnnFusionPrediction, GnnPredictRequest, GnnPrediction } from "../types/gnn";

const API_BASE = getApiBaseUrl();

export async function predictRootCause(payload: GnnPredictRequest): Promise<GnnPrediction> {
  const response = await fetch(`${API_BASE}/gnn/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to run GNN prediction");
  }
  return response.json() as Promise<GnnPrediction>;
}

export async function predictFusionAction(payload: GnnPredictRequest): Promise<GnnFusionPrediction> {
  const response = await fetch(`${API_BASE}/gnn/fusion/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to run GNN fusion prediction");
  }
  return response.json() as Promise<GnnFusionPrediction>;
}
