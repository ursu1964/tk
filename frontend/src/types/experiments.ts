export type ExperimentModelMetric = {
  name: string;
  value: number;
  baseline?: number | null;
  delta?: number | null;
  trend?: string | null;
};

export type ExperimentComparison = {
  baseline_model_id: string;
  candidate_model_id: string;
  baseline: {
    id: string;
    model_name: string;
    version: string;
    status: string;
    environment: string;
    metrics: Record<string, unknown>;
    drift_score: number;
    created_at: string;
  } | null;
  candidate: {
    id: string;
    model_name: string;
    version: string;
    status: string;
    environment: string;
    metrics: Record<string, unknown>;
    drift_score: number;
    created_at: string;
  } | null;
  metrics: ExperimentModelMetric[];
  regression_detected: boolean;
  regressions: string[];
  summary: string[];
};

export type ForecastBacktestPoint = {
  step: number;
  predicted: number;
  actual: number;
  residual: number;
};

export type ForecastBacktestRun = {
  run_id: string;
  incident_id: string;
  scenario_code: string;
  trend: string;
  confidence: number;
  peak: number;
  mean: number;
  points: ForecastBacktestPoint[];
  error_curve: Array<{
    step: number;
    mae: number;
    rmse: number;
  }>;
  summary: string[];
};

export type StatisticalAnalysisSummary = {
  metric_name: string;
  sample_size: number;
  mean: number;
  median: number;
  variance: number;
  stddev: number;
  min: number;
  max: number;
  ci95: {
    lower: number;
    upper: number;
  };
  outliers: number;
  p_value?: number | null;
  conclusion: string;
};
