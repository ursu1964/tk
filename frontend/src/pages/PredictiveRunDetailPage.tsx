import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getPredictiveRun } from "../api/predictive";
import { ControlDecisionCard, ControlPageFrame, ControlSection, ControlTimeline } from "../components/control";
import type { ControlTimelineItem } from "../control/contracts";
import PageStateFrame from "../components/shared/PageStateFrame";
import type { PredictiveRun } from "../types/predictive";
import { useRuntimeEvents } from "../hooks/useRuntimeEvents";

function displayScenarioName(code: string) {
  return code
    .split("_")
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function formatMetric(value: unknown): string {
  if (typeof value === "number") return value.toFixed(2);
  if (typeof value === "string") return value;
  return "n/a";
}

export default function PredictiveRunDetailPage() {
  const navigate = useNavigate();
  const { runId } = useParams();
  const [run, setRun] = useState<PredictiveRun | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      if (!runId) {
        setError("Predictive run id is missing");
        setLoading(false);
        return;
      }
      try {
        setLoading(true);
        setRun(await getPredictiveRun(runId));
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load predictive run");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, [runId]);

  useRuntimeEvents(
    useCallback(
      async (event) => {
        if (event.event_type !== "PredictiveInsightReady") return;
        const eventRunId = String(event.anchors?.analysis_id ?? event.anchors?.job_id ?? "");
        if (!runId || eventRunId !== runId) return;
        try {
          setRun(await getPredictiveRun(runId));
        } catch {
          // keep the current detail view if the refresh races the write
        }
      },
      [runId],
    ),
  );

  const timeline: ControlTimelineItem[] = useMemo(
    () =>
      (run?.baseline_forecast.points ?? []).slice(0, 5).map((point) => {
        const scenarioPoint = run?.forecast.points[point.step - 1];
        const delta = (scenarioPoint?.value ?? point.value) - point.value;
        return {
          id: `detail-${run?.id ?? "run"}-${point.step}`,
          title: `Step ${point.step}`,
          detail: `Baseline ${point.value.toFixed(2)} · Scenario ${(scenarioPoint?.value ?? point.value).toFixed(2)} · Δ ${delta >= 0 ? "+" : ""}${delta.toFixed(2)}`,
          tone: delta > 0 ? "warning" : "stable",
        };
      }),
    [run],
  );

  const modelBreakdown = run?.model_breakdown as
    | {
        markov?: { family: string; version: string; summary: string; confidence: number; score: number; state?: string | null; output: Record<string, unknown> };
        monte_carlo?: { family: string; version: string; summary: string; confidence: number; score: number; state?: string | null; output: Record<string, unknown> };
        lstm?: { family: string; version: string; summary: string; confidence: number; score: number; state?: string | null; output: Record<string, unknown> };
        chaos?: { family: string; version: string; summary: string; confidence: number; score: number; state?: string | null; output: Record<string, unknown> };
        coverage?: string[];
      }
    | undefined;
  const anomalySummary = run?.anomaly_summary as
    | {
        prediction?: { score?: number; level?: string; signals?: string[] };
        swarm?: { conflict_score?: number; anomaly_score?: number; advisory_only?: boolean; consensus?: string | null; majority_action?: string | null };
        risk_level?: string;
        advisory_only?: boolean;
        signals?: string[];
      }
    | undefined;
  const predictiveInsight = run?.predictive_insight as
    | {
        scenario_code?: string;
        risk_score?: number;
        chaos_score?: number;
        predicted_load?: number;
        entropy_current?: number;
        entropy_forecast?: number;
        classification?: string;
        proactive_action?: string;
        advisory_only?: boolean;
        signals?: string[];
        details?: Record<string, unknown>;
      }
    | undefined;
  const hybridReasoning = run?.hybrid_reasoning as
    | {
        mode?: string;
        graph_summary?: { dominant_node?: string | null; dominant_kind?: string | null; global_attention?: number };
        semantic?: { explanation?: string; recommended_action?: string; confidence?: number; safety?: { approval_required?: boolean } };
        recommendation?: { action?: string; confidence?: number; reason?: string; advisory_only?: boolean; alternatives?: string[] };
      }
    | undefined;
  const modelFamilyStrip = [
    modelBreakdown?.markov,
    modelBreakdown?.monte_carlo,
    modelBreakdown?.lstm,
    modelBreakdown?.chaos,
  ]
    .filter(Boolean)
    .map((family) => ({
      family: family?.family ?? "unknown",
      risk: family?.state ?? "n/a",
      confidence: family?.confidence ?? 0,
      score: family?.score ?? 0,
    }))
    .sort((a, b) => b.confidence - a.confidence || a.score - b.score);
  const bestModelFamily = modelFamilyStrip[0];

  if (loading) return <PageStateFrame title="Loading predictive run..." description="Fetching the replayable forecast and model detail." />;
  if (error) return <PageStateFrame title="Failed to load predictive run" description={error} tone="critical" />;
  if (!run) return <PageStateFrame title="Predictive run not found" description="The run id does not match any saved forecast." tone="warning" />;

  return (
    <ControlPageFrame
      title="Predictive Run Detail"
      subtitle="A single replayable forecast with its natural-language input, classification, and audit trail."
      stateLabel={displayScenarioName(run.scenario_code)}
      stateTone="stable"
      kpis={[
        { label: "Incident", value: run.incident_id },
        { label: "Scenario", value: run.scenario_code },
        { label: "Steps", value: run.steps },
        { label: "Chaos", value: run.chaos_intensity.toFixed(2) },
      ]}
    >
      <ControlSection title="Run Summary" subtitle="The exact replayable forecast that was stored.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <div className="surface-card p-4">
            <div className="metric-label">Created</div>
            <div className="mt-1 text-lg font-semibold">{new Date(run.created_at).toLocaleString()}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Status</div>
            <div className="mt-1 text-lg font-semibold">{run.status}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Replay Anchor</div>
            <div className="mt-1 text-lg font-semibold">{run.id}</div>
          </div>
        </div>
      </ControlSection>

      <ControlSection title="Scenario Classification" subtitle="How the natural-language input was interpreted.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          <ControlDecisionCard
            title={displayScenarioName(run.scenario_code)}
            why={[
              `Scenario code: ${run.scenario_code}`,
              `Incident anchor: ${run.incident_id}`,
              run.scenario_description ? "Stored from natural language input." : "Preset scenario profile.",
            ]}
            impact={[
              `Baseline peak ${run.baseline_forecast.peak.toFixed(2)}`,
              `Scenario peak ${run.forecast.peak.toFixed(2)}`,
            ]}
            confidence={Math.round(run.forecast.confidence * 100)}
            risk={run.advisory.risk}
            consequence={run.advisory.recommended_action}
          />
          <div className="surface-card p-4">
            <div className="section-header__title">Shadow AI Plan</div>
            <div className="mt-2 page-state__description">{run.shadow_ai_plan.reason}</div>
            <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-3">
              <div className="surface-card p-3">
                <div className="metric-label">Action</div>
                <div className="font-medium">{run.shadow_ai_plan.action}</div>
              </div>
              <div className="surface-card p-3">
                <div className="metric-label">Root Node</div>
                <div className="font-medium">{run.shadow_ai_plan.root_node ?? "n/a"}</div>
              </div>
              <div className="surface-card p-3">
                <div className="metric-label">Advisory Only</div>
                <div className="font-medium">{run.shadow_ai_plan.advisory_only ? "yes" : "no"}</div>
              </div>
            </div>
          </div>
          <div className="surface-card p-4">
            <div className="section-header__title">Hybrid Reasoning</div>
            <div className="mt-2 page-state__description">{hybridReasoning?.semantic?.explanation ?? "Hybrid reasoning is available in shadow mode."}</div>
            <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-3">
              <div className="surface-card p-3">
                <div className="metric-label">Dominant Node</div>
                <div className="font-medium">{hybridReasoning?.graph_summary?.dominant_node ?? "n/a"}</div>
              </div>
              <div className="surface-card p-3">
                <div className="metric-label">Recommended Action</div>
                <div className="font-medium">{hybridReasoning?.recommendation?.action ?? "n/a"}</div>
              </div>
              <div className="surface-card p-3">
                <div className="metric-label">Approval Required</div>
                <div className="font-medium">{hybridReasoning?.semantic?.safety?.approval_required ? "yes" : "no"}</div>
              </div>
            </div>
          </div>
          <div className="surface-card p-4">
            <div className="section-header__title">Natural Language Scenario</div>
            <div className="mt-2 page-state__description">
              {run.scenario_description ?? "No natural language description was provided for this run."}
            </div>
            <div className="mt-4 flex flex-wrap gap-2 text-xs uppercase tracking-wide text-slate-500">
              <span className="project-chip">{`Classified as ${displayScenarioName(run.scenario_code)}`}</span>
              <span className="project-chip">Replayable</span>
              <span className="project-chip">Anchored</span>
            </div>
          </div>
        </div>
      </ControlSection>

      <ControlSection title="Predictive Insight" subtitle="The pre-incident forecast that feeds proactive guidance.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
          <div className="surface-card p-4">
            <div className="metric-label">Risk Score</div>
            <div className="mt-1 text-2xl font-semibold">{formatMetric(predictiveInsight?.risk_score)}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Entropy Forecast</div>
            <div className="mt-1 text-2xl font-semibold">{formatMetric(predictiveInsight?.entropy_forecast)}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Chaos Score</div>
            <div className="mt-1 text-2xl font-semibold">{formatMetric(predictiveInsight?.chaos_score)}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Proactive Action</div>
            <div className="mt-1 text-2xl font-semibold">{predictiveInsight?.proactive_action ?? "monitor"}</div>
          </div>
        </div>
        <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-3">
          <div className="surface-card p-4">
            <div className="metric-label">Classification</div>
            <div className="mt-1 font-semibold">{predictiveInsight?.classification ?? "n/a"}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Advisory Only</div>
            <div className="mt-1 font-semibold">{predictiveInsight?.advisory_only ? "yes" : "no"}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">LSTM Load</div>
            <div className="mt-1 font-semibold">{formatMetric(predictiveInsight?.predicted_load)}</div>
          </div>
        </div>
        <div className="mt-4 surface-card p-4 text-sm">
          Signals: {predictiveInsight?.signals?.join(" · ") || "n/a"}
        </div>
      </ControlSection>

      <ControlSection title="Forecast Comparison" subtitle="Baseline and scenario are shown side by side.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
          <div className="surface-card p-4">
            <div className="metric-label">Trend</div>
            <div className="mt-1 text-2xl font-semibold">{run.forecast.trend}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Peak</div>
            <div className="mt-1 text-2xl font-semibold">{run.forecast.peak.toFixed(2)}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Mean</div>
            <div className="mt-1 text-2xl font-semibold">{run.forecast.mean.toFixed(2)}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Confidence</div>
            <div className="mt-1 text-2xl font-semibold">{Math.round(run.forecast.confidence * 100)}%</div>
          </div>
        </div>
        <div className="mt-4 surface-card p-4">
          <div className="section-header__title">Baseline vs Scenario Deltas</div>
          <div className="mt-2 grid grid-cols-1 gap-2 text-sm md:grid-cols-3">
            <div>Δ Peak: {run.comparison.peak_delta >= 0 ? "+" : ""}{run.comparison.peak_delta.toFixed(2)}</div>
            <div>Δ Mean: {run.comparison.mean_delta >= 0 ? "+" : ""}{run.comparison.mean_delta.toFixed(2)}</div>
            <div>Δ Confidence: {run.comparison.confidence_delta >= 0 ? "+" : ""}{run.comparison.confidence_delta.toFixed(2)}</div>
          </div>
        </div>
      </ControlSection>

      <ControlSection title="Model Families" subtitle="The runtime models used to produce the run.">
        <div className="mb-4 surface-card p-4">
          <div className="metric-label">Best signal / risk / confidence</div>
          <div className="mt-2 grid grid-cols-1 gap-3 md:grid-cols-3">
            <div className="surface-card p-3">
              <div className="metric-label">Best signal</div>
              <div className="font-medium">{bestModelFamily?.family ?? "n/a"}</div>
            </div>
            <div className="surface-card p-3">
              <div className="metric-label">Risk band</div>
              <div className="font-medium">{bestModelFamily?.risk ?? "n/a"}</div>
            </div>
            <div className="surface-card p-3">
              <div className="metric-label">Confidence</div>
              <div className="font-medium">{Math.round((bestModelFamily?.confidence ?? 0) * 100)}%</div>
            </div>
          </div>
        </div>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          {[
            modelBreakdown?.markov,
            modelBreakdown?.monte_carlo,
            modelBreakdown?.lstm,
            modelBreakdown?.chaos,
          ]
            .filter(Boolean)
            .map((family) => (
              <div key={family?.family} className="surface-card p-4">
                <div className="flex items-center justify-between gap-2">
                  <div className="font-medium">{family?.family}</div>
                  <div className="project-chip">
                    {family?.version}
                  </div>
                </div>
                <div className="mt-2 page-state__description">{family?.summary}</div>
                <div className="mt-3 grid grid-cols-2 gap-2 text-xs">
                  <div className="surface-card p-3">
                    <div className="metric-label">State</div>
                    <div className="font-medium">{family?.state ?? "n/a"}</div>
                  </div>
                  <div className="surface-card p-3">
                    <div className="metric-label">Confidence</div>
                    <div className="font-medium">{Math.round((family?.confidence ?? 0) * 100)}%</div>
                  </div>
                  <div className="surface-card p-3">
                    <div className="metric-label">Score</div>
                    <div className="font-medium">{(family?.score ?? 0).toFixed(2)}</div>
                  </div>
                  <div className="surface-card p-3">
                    <div className="metric-label">Active</div>
                    <div className="font-medium">Yes</div>
                  </div>
                </div>
              </div>
            ))}
        </div>
        <div className="mt-4 surface-card p-4 text-sm">
          Coverage: {(modelBreakdown?.coverage ?? []).join(", ") || "markov, monte_carlo, lstm, chaos"}
        </div>
      </ControlSection>

      <ControlSection title="Anomaly Summary" subtitle="Prediction and swarm anomaly signals are persisted with the run.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
          <div className="surface-card p-4">
            <div className="metric-label">Prediction Level</div>
            <div className="mt-1 text-2xl font-semibold">{anomalySummary?.prediction?.level ?? "n/a"}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Prediction Score</div>
            <div className="mt-1 text-2xl font-semibold">{formatMetric(anomalySummary?.prediction?.score)}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Swarm Advisory</div>
            <div className="mt-1 text-2xl font-semibold">{anomalySummary?.swarm?.advisory_only ? "yes" : "no"}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Risk Level</div>
            <div className="mt-1 text-2xl font-semibold">{anomalySummary?.risk_level ?? "n/a"}</div>
          </div>
        </div>
        <div className="mt-4 surface-card p-4 text-sm">
          Signals: {anomalySummary?.signals?.join(" · ") || "n/a"}
        </div>
      </ControlSection>

      <ControlSection title="Predictive Insight" subtitle="The pre-incident forecast that feeds proactive guidance.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
          <div className="surface-card p-4">
            <div className="metric-label">Risk Score</div>
            <div className="mt-1 text-2xl font-semibold">{formatMetric(predictiveInsight?.risk_score)}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Entropy Forecast</div>
            <div className="mt-1 text-2xl font-semibold">{formatMetric(predictiveInsight?.entropy_forecast)}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Chaos Score</div>
            <div className="mt-1 text-2xl font-semibold">{formatMetric(predictiveInsight?.chaos_score)}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Proactive Action</div>
            <div className="mt-1 text-2xl font-semibold">{predictiveInsight?.proactive_action ?? "monitor"}</div>
          </div>
        </div>
        <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-3">
          <div className="surface-card p-4">
            <div className="metric-label">Classification</div>
            <div className="mt-1 font-semibold">{predictiveInsight?.classification ?? "n/a"}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">Advisory Only</div>
            <div className="mt-1 font-semibold">{predictiveInsight?.advisory_only ? "yes" : "no"}</div>
          </div>
          <div className="surface-card p-4">
            <div className="metric-label">LSTM Load</div>
            <div className="mt-1 font-semibold">{formatMetric(predictiveInsight?.predicted_load)}</div>
          </div>
        </div>
        <div className="mt-4 surface-card p-4 text-sm">
          Signals: {predictiveInsight?.signals?.join(" · ") || "n/a"}
        </div>
      </ControlSection>

      <ControlSection title="Replay Timeline" subtitle="Compact view of the first forecast steps.">
        <ControlTimeline items={timeline} />
      </ControlSection>

      <ControlSection title="Topological Context" subtitle="The learned dependencies and intervention hints for this run.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          <div className="surface-card p-4">
            <div className="section-header__title">Best Interventions</div>
            <div className="mt-3 space-y-2">
              {((run.topology_intelligence as { best_interventions?: Array<{ node: string; intervention_score: number; learned_gain: number; observations: number }> }).best_interventions ?? []).slice(0, 4).map((item) => (
                <div key={item.node} className="surface-card p-3 text-sm">
                  <div className="font-medium">{item.node}</div>
                  <div className="mt-1 page-state__description">Score {item.intervention_score.toFixed(2)} · Gain {item.learned_gain.toFixed(2)} · Observations {item.observations}</div>
                </div>
              ))}
            </div>
          </div>
          <div className="surface-card p-4">
            <div className="section-header__title">Hidden Dependencies</div>
            <div className="mt-3 space-y-2">
              {((run.topology_intelligence as { hidden_dependencies?: Array<{ source: string; target: string; weight: number; shared_incidents: number }> }).hidden_dependencies ?? []).slice(0, 4).map((item) => (
                <div key={`${item.source}-${item.target}`} className="surface-card p-3 text-sm">
                  <div className="font-medium">{item.source} → {item.target}</div>
                  <div className="mt-1 page-state__description">Weight {item.weight.toFixed(2)} · Shared incidents {item.shared_incidents}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </ControlSection>

      <ControlSection title="Actions" subtitle="Jump back to forecasting or to the audit timeline.">
        <div className="flex flex-wrap gap-3">
          <button
            type="button"
            onClick={() =>
              navigate(
                `/forecasting?incidentId=${encodeURIComponent(run.incident_id)}&scenarioCode=${encodeURIComponent(run.scenario_code)}&steps=${encodeURIComponent(String(run.steps))}&chaosIntensity=${encodeURIComponent(String(run.chaos_intensity))}&predictiveRunId=${encodeURIComponent(run.id)}&scenarioDescription=${encodeURIComponent(run.scenario_description ?? "")}`,
              )
            }
            className="button-primary"
          >
            Open in Forecasting
          </button>
          <button
            type="button"
            onClick={() => navigate(`/audit-replay?predictiveRunId=${encodeURIComponent(run.id)}`)}
            className="button-secondary"
          >
            Open in Audit Replay
          </button>
        </div>
      </ControlSection>
    </ControlPageFrame>
  );
}
