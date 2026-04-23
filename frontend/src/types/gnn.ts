export type GnnNodeInput = {
  node_id: string;
  kind: string;
  features: Record<string, number>;
};

export type GnnEdgeInput = {
  source: string;
  target: string;
  weight: number;
};

export type GnnPredictRequest = {
  anchor_incident_id: string | null;
  scenario: string | null;
  nodes: GnnNodeInput[];
  edges: GnnEdgeInput[];
};

export type GnnPrediction = {
  root_node: string | null;
  influence_score: number;
  propagation_path: string[];
  node_scores: Record<string, number>;
  summary: string;
};

export type GnnFusionPrediction = {
  action_id: number;
  action: string;
  root_node: string | null;
  influence_score: number;
  advisory_only: boolean;
  reason: string;
};
