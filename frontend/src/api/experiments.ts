import { getApiBaseUrl } from "./base";
import { backtestMLOpsModel, getMLOpsOverview, getMLOpsLineage } from "./reports";
import type { ExperimentComparison } from "../types/experiments";
import type { MLOpsBacktest } from "../types/report";

const API_BASE = getApiBaseUrl();

export { getMLOpsOverview, getMLOpsLineage, backtestMLOpsModel };

export async function getExperimentComparison(baselineModelId: string, candidateModelId: string): Promise<ExperimentComparison> {
  const [baseline, candidate] = await Promise.all([
    backtestMLOpsModel(baselineModelId),
    backtestMLOpsModel(candidateModelId),
  ]);
  return compareBacktests(baseline, candidate);
}

export function compareBacktests(baseline: MLOpsBacktest, candidate: MLOpsBacktest): ExperimentComparison {
  const baselineMetrics = baseline.metrics ?? {};
  const candidateMetrics = candidate.metrics ?? {};
  const keys = new Set([...Object.keys(baselineMetrics), ...Object.keys(candidateMetrics)]);
  const metrics = Array.from(keys).map((name) => {
    const baselineValue = Number(baselineMetrics[name] ?? 0);
    const candidateValue = Number(candidateMetrics[name] ?? 0);
    const delta = candidateValue - baselineValue;
    return {
      name,
      value: candidateValue,
      baseline: baselineValue,
      delta,
      trend: delta === 0 ? "flat" : delta > 0 ? "up" : "down",
    };
  });

  const regressions = metrics
    .filter((metric) => {
      const lowered = metric.name.toLowerCase();
      if (/(loss|error|drift|latency|rmse|mae|mse)/.test(lowered)) {
        return (metric.delta ?? 0) > 0;
      }
      return (metric.delta ?? 0) < 0;
    })
    .map((metric) => `${metric.name}: ${metric.delta?.toFixed(3) ?? "0.000"}`);

  return {
    baseline_model_id: baseline.model.id,
    candidate_model_id: candidate.model.id,
    baseline: baseline.model,
    candidate: candidate.model,
    metrics,
    regression_detected: regressions.length > 0,
    regressions,
    summary: [
      `Baseline ${baseline.model.model_name} v${baseline.model.version}`,
      `Candidate ${candidate.model.model_name} v${candidate.model.version}`,
      regressions.length > 0 ? "Regression detected" : "No regression detected",
    ],
  };
}
