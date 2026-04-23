import { getApiBaseUrl } from "./base";
import type { TenantRead, TenantSummary } from "../types/tenant";

const API_BASE = getApiBaseUrl();

export async function listTenants(): Promise<TenantRead[]> {
  const response = await fetch(`${API_BASE}/tenants/`);
  if (!response.ok) {
    throw new Error(`Failed to load tenants: ${response.status}`);
  }
  return response.json() as Promise<TenantRead[]>;
}

export async function getCurrentTenant(tenantId?: string): Promise<TenantRead> {
  const params = tenantId ? `?tenant_id=${encodeURIComponent(tenantId)}` : "";
  const response = await fetch(`${API_BASE}/tenants/current${params}`);
  if (!response.ok) {
    throw new Error(`Failed to load current tenant: ${response.status}`);
  }
  return response.json() as Promise<TenantRead>;
}

export async function getTenantSummary(tenantId: string): Promise<TenantSummary> {
  const response = await fetch(`${API_BASE}/tenants/${encodeURIComponent(tenantId)}/summary`);
  if (!response.ok) {
    throw new Error(`Failed to load tenant summary: ${response.status}`);
  }
  return response.json() as Promise<TenantSummary>;
}
