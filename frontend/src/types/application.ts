import type { CmdbContext } from "./cmdb";

export type ApplicationRead = {
  id: string;
  name: string;
  tier: string | null;
  owner: string | null;
  created_at: string | null;
};

export type RelatedServerItem = {
  id: string;
  hostname: string;
  ip_address: string | null;
  environment: string | null;
};

export type RelatedIncidentItem = {
  sys_id: string;
  number: string;
  priority: number | null;
  state: string | null;
  short_description: string | null;
  opened_at: string | null;
};

export type Pressure = {
  pressure_count: number;
  pressure_score: number;
  p1_count: number;
  p2_count: number;
};

export type ApplicationDetailRead = ApplicationRead & {
  server_count: number;
  incident_count: number;
  pressure?: Pressure | null;
  cmdb_context?: CmdbContext | null;
  related_servers: RelatedServerItem[];
  related_incidents: RelatedIncidentItem[];
};
