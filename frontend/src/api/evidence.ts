import { getApiBaseUrl } from "./base";
import type { ReleaseEvidenceIndexRequest, ReleaseEvidenceIndexResponse } from "../types/evidence";

const API_BASE = getApiBaseUrl();

export async function validateReleaseEvidenceIndex(
  payload: ReleaseEvidenceIndexRequest,
): Promise<ReleaseEvidenceIndexResponse> {
  const response = await fetch(`${API_BASE}/reports/evidence-index`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error(`Failed to validate release evidence: ${response.status}`);
  }
  return response.json() as Promise<ReleaseEvidenceIndexResponse>;
}
