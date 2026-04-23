import { getApiBaseUrl } from "./base";
import type { PredictiveJobStatus, PredictiveRun, PredictiveRunRequest } from "../types/predictive";

const API_BASE = getApiBaseUrl();

async function sleep(ms: number) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export async function queuePredictiveScenario(payload: PredictiveRunRequest): Promise<PredictiveJobStatus> {
  const response = await fetch(`${API_BASE}/ml/predictive/async`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to queue predictive scenario");
  }
  return response.json() as Promise<PredictiveJobStatus>;
}

export async function getPredictiveJobStatus(jobId: string): Promise<PredictiveJobStatus> {
  const response = await fetch(`${API_BASE}/ml/predictive/jobs/${encodeURIComponent(jobId)}`);
  if (!response.ok) {
    throw new Error("Failed to load predictive job status");
  }
  return response.json() as Promise<PredictiveJobStatus>;
}

export async function getPredictiveJobResult(jobId: string): Promise<PredictiveRun> {
  const response = await fetch(`${API_BASE}/ml/predictive/jobs/${encodeURIComponent(jobId)}/result`);
  if (!response.ok) {
    throw new Error("Failed to load predictive job result");
  }
  return response.json() as Promise<PredictiveRun>;
}

export async function runPredictiveScenario(payload: PredictiveRunRequest): Promise<PredictiveRun> {
  const job = await queuePredictiveScenario(payload);
  if (job.status === "completed") {
    return getPredictiveJobResult(job.predictive_run_id);
  }

  const maxAttempts = 120;
  for (let attempt = 0; attempt < maxAttempts; attempt += 1) {
    await sleep(500);
    const status = await getPredictiveJobStatus(job.job_id);
    if (status.status === "completed") {
      return getPredictiveJobResult(status.predictive_run_id);
    }
    if (status.status === "failed" || status.status === "dead_letter") {
      throw new Error(status.error_message || "Predictive job failed");
    }
  }

  throw new Error("Timed out waiting for predictive job to complete");
}

export async function getPredictiveRuns(incidentId?: string, limit = 10): Promise<PredictiveRun[]> {
  const params = new URLSearchParams({ limit: String(limit) });
  if (incidentId) {
    params.set("incident_id", incidentId);
  }
  const response = await fetch(`${API_BASE}/ml/predictive/history?${params.toString()}`);
  if (!response.ok) {
    throw new Error("Failed to load predictive history");
  }
  return response.json() as Promise<PredictiveRun[]>;
}

export async function getPredictiveRun(runId: string): Promise<PredictiveRun> {
  const response = await fetch(`${API_BASE}/ml/predictive/${encodeURIComponent(runId)}`);
  if (!response.ok) {
    throw new Error("Failed to load predictive run");
  }
  return response.json() as Promise<PredictiveRun>;
}

export async function getLatestPredictiveRunForIncident(incidentId: string): Promise<PredictiveRun> {
  const response = await fetch(`${API_BASE}/ml/predictive/incident/${encodeURIComponent(incidentId)}`);
  if (!response.ok) {
    throw new Error("Failed to load latest predictive run for incident");
  }
  return response.json() as Promise<PredictiveRun>;
}
