import type { ApplicationDetailRead, ApplicationRead } from "../types/application";
import { getApiBaseUrl } from "./base";

const API_BASE = getApiBaseUrl();

export async function listApplications(): Promise<ApplicationRead[]> {
  const response = await fetch(`${API_BASE}/applications/`);
  if (!response.ok) {
    throw new Error(`Failed to load applications: ${response.status}`);
  }
  return response.json() as Promise<ApplicationRead[]>;
}

export async function getApplication(applicationId: string): Promise<ApplicationDetailRead> {
  const response = await fetch(`${API_BASE}/applications/${applicationId}`);
  if (!response.ok) {
    throw new Error(`Failed to load application: ${response.status}`);
  }
  return response.json() as Promise<ApplicationDetailRead>;
}
