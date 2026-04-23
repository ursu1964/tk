export type RLTrainRequest = {
  tenant_id?: string | null;
  limit: number;
  epochs: number;
};

export type RLDatasetSample = {
  state: Record<string, number>;
  state_vector: number[];
  state_features: string[];
  action: string;
  action_id: number;
  reward: number;
  context: Record<string, unknown>;
  outcome: Record<string, unknown>;
  observability: Array<Record<string, unknown>>;
  observed_at: string;
};

export type RLTrainResult = {
  status: string;
  dataset_size: number;
  dataset_version?: string | null;
  feature_version?: string | null;
  model: {
    id?: string;
    model_name: string;
    version: string;
    status: string;
    environment: string;
    dataset_version?: string | null;
    feature_version?: string | null;
    metrics: Record<string, unknown>;
    drift_score: number;
  };
  history: Array<{
    epoch: number;
    reward: number;
    mean_reward: number;
    action_counts: number[];
  }>;
  samples: RLDatasetSample[];
};

