import type { ServerDetailRead, ServerRead } from "../types/server";
import { getApiBaseUrl } from "./base";

const API_BASE = getApiBaseUrl();

export async function listServers(): Promise<ServerRead[]> {
  const response = await fetch(`${API_BASE}/servers/`);
  if (!response.ok) {
    throw new Error(`Failed to load servers: ${response.status}`);
  }
  return response.json() as Promise<ServerRead[]>;
}

export async function getServer(serverId: string): Promise<ServerDetailRead> {
  const response = await fetch(`${API_BASE}/servers/${serverId}`);
  if (!response.ok) {
    throw new Error(`Failed to load server: ${response.status}`);
  }
  return response.json() as Promise<ServerDetailRead>;
}
