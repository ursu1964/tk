export type CmdbContext = {
  source?: string | null;
  owner_team?: string | null;
  tier?: string | null;
  environment?: string | null;
  customer_facing?: boolean | null;
  criticality?: string | null;
  dependency_count?: number | null;
  blast_radius?: string | null;
  business_effect?: string | null;
  linked_servers?: Array<{
    id: string;
    hostname?: string | null;
    ip_address?: string | null;
    environment?: string | null;
  }>;
  linked_applications?: Array<{
    id: string;
    name?: string | null;
    tier?: string | null;
    owner?: string | null;
  }>;
  linked_incidents?: Array<{
    sys_id: string;
    number?: string | null;
    priority?: number | null;
    state?: string | null;
  }>;
};
