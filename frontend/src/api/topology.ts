import type { TopologyNodeDetail, TopologySummary } from "../types/topology";
import { getApiBaseUrl } from "./base";

const API_BASE = getApiBaseUrl();

export async function getTopologySummary(): Promise<TopologySummary> {
  const response = await fetch(`${API_BASE}/topology/summary`);
  if (!response.ok) {
    throw new Error(`Failed to load topology summary: ${response.status}`);
  }
  return response.json() as Promise<TopologySummary>;
}

export async function getTopologyNode(nodeId: string): Promise<TopologyNodeDetail> {
  const response = await fetch(`${API_BASE}/topology/nodes/${encodeURIComponent(nodeId)}`);
  if (!response.ok) {
    throw new Error(`Failed to load topology node: ${response.status}`);
  }
  return response.json() as Promise<TopologyNodeDetail>;
}
