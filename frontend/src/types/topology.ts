import type { CmdbContext } from "./cmdb";

export type TopologyNodeSummary = {
  node: string;
  kind: string;
  base_chaos: number;
  effective_chaos: number;
  owner_team?: string | null;
  customer_facing?: boolean;
  dependency_count?: number;
  blast_radius?: string | null;
};

export type TopologyIntelligence = {
  learned_edge_weights: Record<string, number>;
  node_influence: Record<string, number>;
  hidden_dependencies: Array<{
    source: string;
    target: string;
    weight: number;
    shared_incidents: number;
  }>;
  best_interventions: Array<{
    node: string;
    kind: string;
    effective_chaos: number;
    learned_gain: number;
    intervention_score: number;
    observations: number;
  }>;
  counterfactuals: Array<{
    node: string;
    recommended_action: string;
    system_chaos_before: number;
    system_chaos_after: number;
    predicted_delta: number;
    confidence: number;
  }>;
  graph_learning_source: string;
  causal_note: string;
};

export type TopologySummary = {
  node_count: number;
  edge_count: number;
  graph: Record<string, string[]>;
  base_chaos: Record<string, number>;
  effective_chaos: Record<string, number>;
  critical_nodes: TopologyNodeSummary[];
  system_chaos: number;
  topology_intelligence?: TopologyIntelligence;
};

export type TopologyNodeDetail = {
  node_id: string;
  kind: string;
  label: string;
  metadata: Record<string, unknown>;
  cmdb_context?: CmdbContext | null;
  base_chaos: number;
  effective_chaos: number;
  upstream: string[];
  downstream: string[];
  related_incidents: Array<{
    sys_id: string;
    number: string;
    priority: number | null;
    state: string | null;
    short_description: string | null;
    opened_at: string | null;
  }>;
  related_servers?: Array<{
    id: string;
    hostname: string;
    ip_address: string | null;
    environment: string | null;
  }>;
  related_applications?: Array<{
    id: string;
    name: string;
    tier: string | null;
    owner: string | null;
  }>;
};
