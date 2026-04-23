import { useCallback, useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import {
  getPredictiveJobResult,
  getPredictiveJobStatus,
  getPredictiveRun,
  getPredictiveRuns,
  queuePredictiveScenario,
} from "../api/predictive";
import { getReportPreview } from "../api/reports";
import { getIncident, listIncidents } from "../api/incidents";
import { ControlDecisionCard, ControlPageFrame, ControlSection, ControlStateBadge, ControlTimeline } from "../components/control";
import LearningFeedbackCard from "../components/reports/LearningFeedbackCard";
import ChapterCoachCard from "../components/shared/ChapterCoachCard";
import LearningLoopRibbon from "../components/shared/LearningLoopRibbon";
import WorkflowGuide from "../components/shared/WorkflowGuide";
import type { ControlTimelineItem } from "../control/contracts";
import type { IncidentDetailRead, IncidentRead } from "../types/incident";
import type { PredictiveRun } from "../types/predictive";
import type { ReportLearningSummary } from "../types/report";
import { useRuntimeEvents } from "../hooks/useRuntimeEvents";
import { readForecastingQueryState, type ForecastingPresetCode } from "../lib/forecastingQuery";

const scenarioPresets = [
  {
    code: "cascade_failure",
    title: "Cascade Failure",
    description: "Detect the root cause and stop propagation before the blast radius grows.",
    risk: "medium",
  },
  {
    code: "silent_degradation",
    title: "Silent Degradation",
    description: "Treat drift as an early warning and prevent the next incident wave.",
    risk: "low",
  },
  {
    code: "false_positive_storm",
    title: "False-Positive Storm",
    description: "Filter noise, prioritize the top actions, and avoid operator overload.",
    risk: "medium",
  },
] as const;

function scenarioSettingsFromPriority(priority?: number | null) {
  if (priority != null && priority <= 1) {
    return { scenarioCode: "cascade_failure" as const, steps: 10, chaosIntensity: 0.7 };
  }
  if (priority != null && priority >= 3) {
    return { scenarioCode: "silent_degradation" as const, steps: 6, chaosIntensity: 0.35 };
  }
  return { scenarioCode: "false_positive_storm" as const, steps: 8, chaosIntensity: 0.55 };
}

function formatMetric(value: unknown): string {
  if (typeof value === "number") return value.toFixed(2);
  if (typeof value === "string") return value;
  return "n/a";
}

function displayScenarioName(code: string) {
  const preset = scenarioPresets.find((scenario) => scenario.code === code);
  if (preset) return preset.title;
  return code
    .split("_")
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

export default function ForecastingPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [incidents, setIncidents] = useState<IncidentRead[]>([]);
  const [incident, setIncident] = useState<IncidentDetailRead | null>(null);
  const initialQuery = useMemo(() => readForecastingQueryState(searchParams), [searchParams]);
  const [selectedIncidentId, setSelectedIncidentId] = useState<string | null>(initialQuery.incidentId);
  const [scenarioCode, setScenarioCode] = useState<ForecastingPresetCode>(initialQuery.scenarioCode);
  const [scenarioDescription, setScenarioDescription] = useState<string>(initialQuery.scenarioDescription);
  const [steps, setSteps] = useState(initialQuery.steps);
  const [chaosIntensity, setChaosIntensity] = useState(initialQuery.chaosIntensity);
  const [prediction, setPrediction] = useState<PredictiveRun | null>(null);
  const [predictiveJobState, setPredictiveJobState] = useState<string | null>(null);
  const [history, setHistory] = useState<PredictiveRun[]>([]);
  const [learningSummary, setLearningSummary] = useState<ReportLearningSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        setIncident(null);
        setPrediction(null);
        setPredictiveJobState(null);
        const rows = await listIncidents(20, 0);
        setIncidents(rows);
        try {
          const reportPreview = await getReportPreview("7d");
          setLearningSummary(reportPreview.learning_summary);
        } catch {
          setLearningSummary(null);
        }
        const query = readForecastingQueryState(searchParams);
        setSelectedIncidentId(query.incidentId ?? null);
        setScenarioCode(query.scenarioCode);
        setScenarioDescription(query.scenarioDescription);
        setSteps(query.steps);
        setChaosIntensity(query.chaosIntensity);
        const predictiveRunId = query.predictiveRunId;
        if (predictiveRunId) {
          const run = await getPredictiveRun(predictiveRunId);
          const detail = await getIncident(run.incident_id);
          setSelectedIncidentId(run.incident_id);
          setIncident(detail);
          setScenarioCode(run.scenario_code as (typeof scenarioPresets)[number]["code"]);
          setScenarioDescription(run.scenario_description ?? "");
          setSteps(run.steps);
          setChaosIntensity(run.chaos_intensity);
          setPrediction(run);
          setHistory(await getPredictiveRuns(run.incident_id, 5));
          setError(null);
          return;
        }
        const seedId = query.incidentId ?? rows[0]?.sys_id ?? null;
        setSelectedIncidentId(seedId);
        setIncident(seedId ? await getIncident(seedId) : null);
        setHistory(seedId ? await getPredictiveRuns(seedId, 5) : []);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load forecasting data");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, [searchParams]);

  useRuntimeEvents(
    useCallback(
      async (event) => {
        if (event.event_type !== "PredictiveInsightReady") return;
        const anchors = (event.anchors ?? {}) as Record<string, unknown>;
        const data = (event.data ?? {}) as Record<string, unknown>;
        const predictiveInsight = (data.predictive_insight ?? {}) as Record<string, unknown>;
        const eventIncidentId = String(anchors.incident_id ?? predictiveInsight.incident_id ?? "");
        if (!selectedIncidentId || eventIncidentId !== selectedIncidentId) return;
        const predictiveRunId = String(anchors.analysis_id ?? anchors.job_id ?? "");
        if (!predictiveRunId) return;
        try {
          const run = await getPredictiveRun(predictiveRunId);
          setPrediction(run);
          setScenarioDescription(run.scenario_description ?? scenarioDescription);
          setHistory(await getPredictiveRuns(selectedIncidentId, 5));
          setPredictiveJobState("completed");
        } catch {
          // keep the existing forecast on transient websocket refresh errors
        }
      },
      [scenarioDescription, selectedIncidentId],
    ),
  );

  async function handleIncidentSelect(id: string) {
    try {
      setSelectedIncidentId(id);
      const detail = await getIncident(id);
      setIncident(detail);
      setHistory(await getPredictiveRuns(id, 5));
      const settings = scenarioSettingsFromPriority(detail.priority);
      setScenarioCode(settings.scenarioCode);
      setScenarioDescription("");
      setSteps(settings.steps);
      setChaosIntensity(settings.chaosIntensity);
      setPrediction(null);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load incident anchor");
    }
  }

  async function handleRun() {
    if (!selectedIncidentId) return;
    try {
      setRunning(true);
      setPredictiveJobState("queued");
      const job = await queuePredictiveScenario({
        incident_id: selectedIncidentId,
        scenario_code: scenarioCode,
        steps,
        chaos_intensity: chaosIntensity,
        scenario_description: scenarioDescription.trim() || null,
      });
      let status = await getPredictiveJobStatus(job.job_id);
      setPredictiveJobState(status.status);
      for (let attempt = 0; attempt < 120 && status.status !== "completed" && status.status !== "failed" && status.status !== "dead_letter"; attempt += 1) {
        await new Promise((resolve) => setTimeout(resolve, 500));
        status = await getPredictiveJobStatus(job.job_id);
        setPredictiveJobState(status.status);
      }
      if (status.status !== "completed") {
        throw new Error(status.error_message || "Predictive job did not complete");
      }
      const result = await getPredictiveJobResult(status.predictive_run_id);
      setPrediction(result);
      setScenarioDescription((result.scenario_description as string | null) ?? scenarioDescription);
      setHistory(await getPredictiveRuns(selectedIncidentId, 5));
      setPredictiveJobState("completed");
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run predictive scenario");
      setPredictiveJobState("failed");
    } finally {
      setRunning(false);
    }
  }

  const learningLoopNote = learningSummary
    ? `Today Forecasting learned by comparing what the model expected with how the stored runs actually drifted.`
    : null;

  const currentScenario = useMemo(
    () => scenarioPresets.find((scenario) => scenario.code === scenarioCode) ?? scenarioPresets[0],
    [scenarioCode],
  );
  const rlTrainingHref = useMemo(() => {
    const params = new URLSearchParams();
    const tenantId = searchParams.get("tenant_id") ?? searchParams.get("tenantId") ?? "default";
    const datasetLimit = Math.max(20, Math.min(200, steps * 5));
    params.set("tenant_id", tenantId);
    params.set("limit", String(datasetLimit));
    params.set("epochs", "5");
    if (selectedIncidentId) {
      params.set("incident_id", selectedIncidentId);
    }
    params.set("scenario_code", scenarioCode);
    return `/rl-training?${params.toString()}`;
  }, [searchParams, selectedIncidentId, scenarioCode, steps]);

  const businessImpact = useMemo(() => {
    if (!prediction) return null;
    const staff = Number(prediction.predictive_insight.predicted_load ?? 0) >= 70 ? 4 : Number(prediction.predictive_insight.predicted_load ?? 0) >= 45 ? 3 : 2;
    const breaches = Number(prediction.simulation.metrics?.predicted_breaches ?? prediction.comparison.peak_delta ?? 0);
    const expectedImpact = String(prediction.advisory.expected_impact ?? "Reduce blast radius");
    const businessValue =
      breaches >= 3
        ? "Acting on this forecast now can protect customer experience and keep support effort from snowballing."
        : staff >= 3
          ? "The main business win is in preventing more manual work while the incident is still contained."
          : "This forecast mainly helps you avoid a future support spike by stabilizing the top path early.";
    return {
      businessValue,
      expectedImpact,
      workload: `${staff} staff recommended`,
      customerRisk: breaches >= 3 ? "High" : breaches >= 1 ? "Moderate" : "Lower",
    };
  }, [prediction]);

  if (loading) return <div className="p-6">Loading forecasting...</div>;
  if (error) return <div className="p-6 text-red-600">Failed to load forecasting: {error}</div>;

  const forecastTimeline: ControlTimelineItem[] = (prediction?.forecast.points ?? []).map((point) => ({
    id: `step-${point.step}`,
    title: `Step ${point.step}`,
    detail: `Value ${point.value.toFixed(2)} · Range ${point.lower.toFixed(2)} - ${point.upper.toFixed(2)} · Confidence ${Math.round(point.confidence * 100)}%`,
    tone: point.value >= (prediction?.forecast.points[0]?.value ?? point.value) ? "warning" : "stable",
  }));

  const topologyHints = prediction?.topology_intelligence as
    | {
        best_interventions?: Array<{
          node: string;
          kind: string;
          effective_chaos: number;
          learned_gain: number;
          intervention_score: number;
          observations: number;
        }>;
        hidden_dependencies?: Array<{
          source: string;
          target: string;
          weight: number;
          shared_incidents: number;
        }>;
      }
    | undefined;
  const modelBreakdown = prediction?.model_breakdown as
    | {
        feature_vector?: Record<string, number>;
        markov?: { family: string; version: string; summary: string; confidence: number; score: number; state?: string | null; output: Record<string, unknown> };
        monte_carlo?: { family: string; version: string; summary: string; confidence: number; score: number; state?: string | null; output: Record<string, unknown> };
        lstm?: { family: string; version: string; summary: string; confidence: number; score: number; state?: string | null; output: Record<string, unknown> };
        chaos?: { family: string; version: string; summary: string; confidence: number; score: number; state?: string | null; output: Record<string, unknown> };
        evaluation?: Record<string, unknown>;
        coverage?: string[];
      }
    | undefined;
  const anomalySummary = prediction?.anomaly_summary as
    | {
        prediction?: { score?: number; level?: string; signals?: string[] };
        swarm?: { conflict_score?: number; anomaly_score?: number; advisory_only?: boolean; consensus?: string | null; majority_action?: string | null };
        risk_level?: string;
        advisory_only?: boolean;
        signals?: string[];
      }
    | undefined;
  const predictiveInsight = prediction?.predictive_insight as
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
  const hybridReasoning = prediction?.hybrid_reasoning as
    | {
        mode?: string;
        graph_summary?: { dominant_node?: string | null; dominant_kind?: string | null; global_attention?: number };
        semantic?: {
          explanation?: string;
          recommended_action?: string;
          confidence?: number;
          safety?: { approval_required?: boolean };
          cmdb_source?: string;
          cmdb_context?: {
            owner_team?: string | null;
            criticality?: string | null;
            customer_facing?: boolean | null;
            blast_radius?: string | null;
            business_effect?: string | null;
            source?: string | null;
          };
        };
        recommendation?: {
          action?: string;
          confidence?: number;
          reason?: string;
          advisory_only?: boolean;
          alternatives?: string[];
          business_value?: string;
          why_this_matters?: string;
          human_approval_required?: boolean;
          cmdb_source?: string;
          cmdb_context?: {
            owner_team?: string | null;
            criticality?: string | null;
            customer_facing?: boolean | null;
            blast_radius?: string | null;
            business_effect?: string | null;
            source?: string | null;
          };
        };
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

  const comparisonPoints = (prediction?.forecast.points ?? []).map((point, index) => ({
    step: point.step,
    baseline: prediction?.baseline_forecast.points[index]?.value ?? point.value,
    scenario: point.value,
  }));

  const chartWidth = 520;
  const chartHeight = 220;
  const chartPad = 24;
  const chartMax = Math.max(
    1,
    ...comparisonPoints.flatMap((point) => [point.baseline, point.scenario]),
  );
  const chartMin = Math.min(
    0,
    ...comparisonPoints.flatMap((point) => [point.baseline, point.scenario]),
  );

  function scalePoint(value: number, index: number) {
    const xRange = Math.max(1, comparisonPoints.length - 1);
    const x = chartPad + (index / xRange) * (chartWidth - chartPad * 2);
    const y = chartHeight - chartPad - ((value - chartMin) / Math.max(1, chartMax - chartMin)) * (chartHeight - chartPad * 2);
    return `${x},${y}`;
  }

  const replayTimeline: ControlTimelineItem[] = (prediction?.baseline_forecast.points ?? []).slice(0, 3).map((point) => {
    const scenarioPoint = prediction?.forecast.points[point.step - 1];
    const delta = (scenarioPoint?.value ?? point.value) - point.value;
    return {
      id: `replay-${point.step}`,
      title: `Replay ${point.step}`,
      detail: `Baseline ${point.value.toFixed(2)} · Scenario ${(scenarioPoint?.value ?? point.value).toFixed(2)} · Δ ${delta >= 0 ? "+" : ""}${delta.toFixed(2)}`,
      tone: "neutral",
    };
  });

  const scenarioDraft = scenarioDescription.trim();
  const scenarioPreviewTitle = scenarioDraft ? scenarioDraft.slice(0, 90) : currentScenario.title;
  const scenarioSummary = scenarioDraft ? `${scenarioDraft.slice(0, 96)}${scenarioDraft.length > 96 ? "…" : ""}` : currentScenario.description;
  const predictiveStateTone =
    predictiveJobState === "queued" || predictiveJobState === "pending"
      ? "watch"
      : predictiveJobState === "running"
        ? "warning"
        : predictiveJobState === "completed"
          ? "stable"
          : predictiveJobState === "failed" || predictiveJobState === "dead_letter"
            ? "critical"
            : "neutral";
  const forecastNarrative = prediction
    ? {
        trendText:
          prediction.forecast.trend.toLowerCase().includes("up") || prediction.forecast.trend.toLowerCase().includes("rise")
            ? "the forecast is trending upward"
            : prediction.forecast.trend.toLowerCase().includes("down")
              ? "the forecast is trending downward"
              : "the forecast is staying fairly steady",
        pressureText:
          prediction.comparison.peak_delta >= 0 || prediction.comparison.mean_delta >= 0
            ? "the scenario is adding extra pressure compared with the baseline"
            : "the scenario is easing pressure compared with the baseline",
        confidenceText:
          prediction.forecast.confidence >= 0.8
            ? "the model is fairly confident"
            : prediction.forecast.confidence >= 0.6
              ? "the model is moderately confident"
              : "the model is still uncertain",
        peakDeltaText:
          Math.abs(prediction.comparison.peak_delta) < 0.01
            ? "the peak barely changes"
            : prediction.comparison.peak_delta >= 0
              ? `the peak rises by ${prediction.comparison.peak_delta.toFixed(2)}`
              : `the peak drops by ${Math.abs(prediction.comparison.peak_delta).toFixed(2)}`,
        meanDeltaText:
          Math.abs(prediction.comparison.mean_delta) < 0.01
            ? "the average pressure stays nearly the same"
            : prediction.comparison.mean_delta >= 0
              ? `the average pressure rises by ${prediction.comparison.mean_delta.toFixed(2)}`
              : `the average pressure drops by ${Math.abs(prediction.comparison.mean_delta).toFixed(2)}`,
      }
    : null;
  const cmdbContext = incident?.cmdb_context ?? null;
  const effectiveCmdbContext = cmdbContext ?? hybridReasoning?.recommendation?.cmdb_context ?? hybridReasoning?.semantic?.cmdb_context ?? null;
  const cmdbSource = effectiveCmdbContext?.source ?? hybridReasoning?.recommendation?.cmdb_source ?? hybridReasoning?.semantic?.cmdb_source ?? "local";

  return (
    <ControlPageFrame
      title="Forecasting"
      subtitle="Scenario builder and forecast comparison for an incident-scoped execution context."
      stateLabel={currentScenario.title}
      stateTone={currentScenario.risk === "medium" ? "watch" : "stable"}
      kpis={[
        { label: "Selected incident", value: incident?.number ?? "N/A" },
        { label: "Scenario", value: currentScenario.title },
        { label: "Chaos", value: chaosIntensity.toFixed(2) },
        { label: "Steps", value: steps },
      ]}
    >
      <LearningLoopRibbon note={learningLoopNote} />

      <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        Start with a ticket, then run a scenario to see how pressure, chaos, and response choices change the forecast.
      </div>
      <div className="rounded-2xl border border-dashed border-slate-300 bg-slate-50 p-3 text-sm text-slate-700">
        <div className="font-semibold text-slate-900">Agent lifecycle in this page</div>
        <pre className="mt-2 whitespace-pre-wrap font-mono text-xs leading-6 text-slate-600">{`signal / tick
  -> ObservabilityAgent
  -> DiagnosisAgent
  -> ForecastAgent
  -> DecisionAgent
  -> ExecutionAgent
  -> outcome / memory / audit trail`}</pre>
        <div className="mt-2 text-xs text-slate-600">
          Forecasting sits after observability and diagnosis, then helps the decision step estimate risk before Action Center approves anything.
        </div>
      </div>

      <WorkflowGuide
        title="How to use Forecasting"
        intro="Use this page when you want to simulate what might happen next."
        steps={[
          { title: "Anchor a ticket", detail: "Pick the incident that should drive the forecast context." },
          { title: "Choose a scenario", detail: "Select a preset or type a natural-language scenario description." },
          { title: "Run and compare", detail: "Read the queue status, compare baseline vs scenario, and review the plain-English summary." },
        ]}
        links={[
          { label: "Open Incident Analysis", to: "/incident-analysis" },
          { label: "Open Action Center", to: "/action-center" },
          { label: "Open Analysis Builder", to: "/analysis-builder" },
        ]}
        footer="Forecasting helps you test the next move before you commit to it."
      />

      <ControlSection title="Incident Anchor" subtitle="Pick the incident that drives the forecast context.">
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
          {incidents.map((item) => (
            <button
              key={item.sys_id}
              type="button"
              onClick={() => void handleIncidentSelect(item.sys_id)}
              className={`rounded-2xl border p-4 text-left transition ${
                selectedIncidentId === item.sys_id ? "border-slate-900 bg-slate-50" : "hover:bg-slate-50"
              }`}
            >
              <div className="font-medium">{item.number}</div>
              <div className="mt-1 text-sm text-slate-600">{item.short_description ?? "No description"}</div>
              <div className="mt-2 text-xs text-slate-500">
                P{item.priority ?? "N/A"} · {item.state ?? "N/A"}
              </div>
            </button>
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Execution Context" subtitle="The incident-scoped anchor that feeds the predictive engine.">
        {incident?.execution_context ? (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
            <div className="rounded-2xl border p-4">
              <div className="text-sm text-slate-500">Environment</div>
              <div className="mt-1 text-xl font-semibold">{incident.execution_context.environment ?? "unknown"}</div>
            </div>
            <div className="rounded-2xl border p-4">
              <div className="text-sm text-slate-500">CMDB CI</div>
              <div className="mt-1 text-xl font-semibold">{incident.execution_context.cmdb_ci ?? "n/a"}</div>
            </div>
            <div className="rounded-2xl border p-4">
              <div className="text-sm text-slate-500">Related Servers</div>
              <div className="mt-1 text-xl font-semibold">{incident.execution_context.related_servers.length}</div>
            </div>
            <div className="rounded-2xl border p-4">
              <div className="text-sm text-slate-500">Related Apps</div>
              <div className="mt-1 text-xl font-semibold">{incident.execution_context.related_applications.length}</div>
            </div>
            <div className="rounded-2xl border p-4">
              <div className="text-sm text-slate-500">Related Events</div>
              <div className="mt-1 text-xl font-semibold">{incident.execution_context.related_events.length}</div>
            </div>
            <div className="rounded-2xl border p-4">
              <div className="text-sm text-slate-500">Correlation ID</div>
              <div className="mt-1 text-sm font-semibold">{incident.execution_context.correlation_id ?? "n/a"}</div>
            </div>
          </div>
        ) : (
          <div className="text-sm text-slate-500">No execution context available.</div>
        )}
      </ControlSection>

      <ControlSection title="CMDB context used by the forecast" subtitle="This is the ownership layer that shaped the agent’s answer.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Source</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{cmdbSource}</div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Owner team</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{effectiveCmdbContext?.owner_team ?? "N/A"}</div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Criticality</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{effectiveCmdbContext?.criticality ?? "N/A"}</div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Blast radius</div>
            <div className="mt-2 text-xl font-semibold text-[var(--ink)]">{effectiveCmdbContext?.blast_radius ?? "N/A"}</div>
          </div>
        </div>
        <div className="mt-4 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-4 text-sm text-[var(--text-muted)]">
          {effectiveCmdbContext?.business_effect ??
            "The CMDB context explains which team owns the path and how the forecast should be interpreted in business terms."}
        </div>
      </ControlSection>

      <ControlSection title="Scenario Builder" subtitle="Tune the forecast path before generating the comparison.">
        <ChapterCoachCard
          title="How to build a forecast scenario"
          example="A slow database outage starts small, then the customer portal begins to lag, so you test whether the pressure keeps climbing."
          mistake="Using a scenario that is too vague to explain what changed or which tenant feels it first."
          nextStep="Run the comparison, then use the learning feedback to decide whether to act early."
        />
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
          {scenarioPresets.map((scenario) => {
            const active = scenario.code === scenarioCode;
            return (
              <button
                key={scenario.code}
                type="button"
                onClick={() => setScenarioCode(scenario.code)}
                className={`rounded-2xl border p-4 text-left transition ${
                  active ? "border-slate-900 bg-slate-50" : "hover:bg-slate-50"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <div className="font-semibold">{scenario.title}</div>
                  <div className="text-xs uppercase tracking-wide text-slate-500">{scenario.risk}</div>
                </div>
                <div className="mt-2 text-sm text-slate-600">{scenario.description}</div>
              </button>
            );
          })}
        </div>

        <div className="mt-4 rounded-2xl border border-slate-200 bg-white p-4">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <div className="text-sm font-medium text-slate-700">Create Scenario From Text</div>
              <div className="text-xs text-slate-500">
                Write a plain-language scenario and the engine will classify it into a replayable profile before execution.
              </div>
            </div>
            <div className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-600">
              {scenarioDraft ? "Text scenario" : "Preset scenario"}
            </div>
          </div>
          <label className="mt-4 block space-y-2 text-sm font-medium text-slate-700">
            <div>Natural Language Scenario</div>
            <textarea
              value={scenarioDescription}
              onChange={(event) => setScenarioDescription(event.target.value)}
              placeholder="Example: Simulate a DB outage that starts as a slow degradation, spreads to API latency, and requires a cautious restart order."
              rows={4}
              className="w-full rounded-2xl border border-slate-200 bg-white p-3 text-sm text-slate-900 outline-none transition focus:border-slate-900"
            />
            <div className="text-xs text-slate-500">
              Describe the scenario in plain language. The engine will classify it into a replayable scenario profile and preserve the text in the audit trail.
            </div>
          </label>

          <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-4">
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div className="text-xs uppercase tracking-wide text-slate-400">Preview Title</div>
              <div className="mt-1 text-sm font-semibold text-slate-800">{scenarioPreviewTitle}</div>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div className="text-xs uppercase tracking-wide text-slate-400">Classified As</div>
              <div className="mt-1 text-sm font-semibold text-slate-800">{displayScenarioName(scenarioCode)}</div>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div className="text-xs uppercase tracking-wide text-slate-400">Replay Tag</div>
              <div className="mt-1 text-sm font-semibold text-slate-800">{scenarioDraft ? "Stored as natural language" : "Preset profile only"}</div>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div className="text-xs uppercase tracking-wide text-slate-400">Run Shape</div>
              <div className="mt-1 text-sm font-semibold text-slate-800">
                {steps} steps · {chaosIntensity.toFixed(2)} chaos
              </div>
            </div>
          </div>
        </div>

        <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2">
          <label className="space-y-2 text-sm font-medium text-slate-700">
            <div>Forecast Steps</div>
            <input
              type="range"
              min={3}
              max={12}
              value={steps}
              onChange={(event) => setSteps(Number(event.target.value))}
              className="w-full"
            />
            <div className="text-xs text-slate-500">{steps} steps</div>
          </label>

          <label className="space-y-2 text-sm font-medium text-slate-700">
            <div>Chaos Intensity</div>
            <input
              type="range"
              min={0}
              max={1}
              step={0.05}
              value={chaosIntensity}
              onChange={(event) => setChaosIntensity(Number(event.target.value))}
              className="w-full"
            />
            <div className="text-xs text-slate-500">{chaosIntensity.toFixed(2)}</div>
          </label>
        </div>

        <div className="mt-4">
          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={() => void handleRun()}
              disabled={!selectedIncidentId || running}
              className="rounded-xl border border-slate-900 bg-slate-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
            >
              {running ? "Queueing & Running..." : "Run Predictive Comparison"}
            </button>
            <Link
              to={rlTrainingHref}
              className="rounded-xl border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:border-slate-900 hover:text-slate-900"
            >
              Open RL Training
            </Link>
            <div className="rounded-full border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-600">
              <span className="font-medium text-slate-700">Scenario:</span>{" "}
              {scenarioDraft ? `Text • ${scenarioPreviewTitle}` : scenarioPreviewTitle}
              <span className="mx-2 text-slate-300">|</span>
              <span className="font-medium text-slate-700">Classified:</span> {displayScenarioName(scenarioCode)}
            </div>
          </div>
          {predictiveJobState ? (
            <div className="mt-3 flex flex-wrap items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-xs text-slate-600">
              <ControlStateBadge label="Predictive job" tone={predictiveStateTone} detail={predictiveJobState} />
              <span>
                {predictiveJobState === "queued"
                  ? "The request has been queued and is waiting for the predictive worker."
                  : predictiveJobState === "running"
                    ? "The predictive worker is processing the incident now."
                    : predictiveJobState === "completed"
                      ? "The forecast is ready."
                      : predictiveJobState === "failed" || predictiveJobState === "dead_letter"
                        ? "The predictive job failed."
                        : "The predictive job is in progress."}
              </span>
            </div>
          ) : null}
          <div className="mt-2 text-xs text-slate-500">
            Preview: {scenarioSummary}
          </div>
        </div>
      </ControlSection>

      {learningSummary ? <LearningFeedbackCard data={learningSummary} /> : null}

      {prediction ? (
        <>
          <ControlSection title="Forecast Comparison" subtitle="The predicted pressure path and its confidence band.">
            <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">Trend</div>
                <div className="mt-1 text-2xl font-semibold">{prediction.forecast.trend}</div>
              </div>
              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">Peak</div>
                <div className="mt-1 text-2xl font-semibold">{prediction.forecast.peak.toFixed(2)}</div>
              </div>
              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">Mean</div>
                <div className="mt-1 text-2xl font-semibold">{prediction.forecast.mean.toFixed(2)}</div>
              </div>
              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">Confidence</div>
                <div className="mt-1 text-2xl font-semibold">{Math.round(prediction.forecast.confidence * 100)}%</div>
              </div>
            </div>

            {forecastNarrative ? (
              <div className="mt-4 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-4 text-sm text-[var(--text-soft)]">
                <div className="font-semibold text-[var(--text)]">Plain-English summary</div>
                <div className="mt-2 space-y-2">
                  <div>{forecastNarrative.trendText}.</div>
                  <div>{forecastNarrative.pressureText}.</div>
                  <div>
                    {forecastNarrative.peakDeltaText}, {forecastNarrative.meanDeltaText}, and {forecastNarrative.confidenceText}.
                  </div>
                </div>
              </div>
            ) : null}

            <div className="mt-6 rounded-2xl border border-slate-200 bg-white p-4">
              <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
                <div>
                  <div className="text-sm font-medium text-slate-700">Baseline vs Scenario Chart</div>
                  <div className="text-xs text-slate-500">
                    Baseline is dashed. Scenario is solid. Higher values mean more operational pressure.
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-2 text-xs text-slate-500 md:grid-cols-4">
                  <div className="rounded-lg bg-slate-50 px-3 py-2">
                    <div className="uppercase tracking-wide text-slate-400">Baseline</div>
                    <div className="font-medium text-slate-700">{prediction.comparison.baseline_trend}</div>
                  </div>
                  <div className="rounded-lg bg-slate-50 px-3 py-2">
                    <div className="uppercase tracking-wide text-slate-400">Scenario</div>
                    <div className="font-medium text-slate-700">{prediction.comparison.scenario_trend}</div>
                  </div>
                  <div className="rounded-lg bg-slate-50 px-3 py-2">
                    <div className="uppercase tracking-wide text-slate-400">Δ Peak</div>
                    <div className="font-medium text-slate-700">
                      {prediction.comparison.peak_delta >= 0 ? "+" : ""}
                      {prediction.comparison.peak_delta.toFixed(2)}
                    </div>
                  </div>
                  <div className="rounded-lg bg-slate-50 px-3 py-2">
                    <div className="uppercase tracking-wide text-slate-400">Δ Mean</div>
                    <div className="font-medium text-slate-700">
                      {prediction.comparison.mean_delta >= 0 ? "+" : ""}
                      {prediction.comparison.mean_delta.toFixed(2)}
                    </div>
                  </div>
                </div>
              </div>
              <svg viewBox={`0 0 ${chartWidth} ${chartHeight}`} className="h-56 w-full">
                <rect x="0" y="0" width={chartWidth} height={chartHeight} rx="16" className="fill-slate-50" />
                {comparisonPoints.length > 1 ? (
                  <>
                    <polyline
                      fill="none"
                      stroke="#64748b"
                      strokeDasharray="6 4"
                      strokeWidth="2"
                      points={comparisonPoints.map((point, index) => scalePoint(point.baseline, index)).join(" ")}
                    />
                    <polyline
                      fill="none"
                      stroke="#0f172a"
                      strokeWidth="3"
                      points={comparisonPoints.map((point, index) => scalePoint(point.scenario, index)).join(" ")}
                    />
                    {comparisonPoints.map((point, index) => (
                      <g key={point.step}>
                        <circle cx={scalePoint(point.scenario, index).split(",")[0]} cy={scalePoint(point.scenario, index).split(",")[1]} r="3.5" fill="#0f172a" />
                        <circle cx={scalePoint(point.baseline, index).split(",")[0]} cy={scalePoint(point.baseline, index).split(",")[1]} r="3.5" fill="#64748b" />
                      </g>
                    ))}
                  </>
                ) : null}
              </svg>
              <div className="mt-3 flex flex-wrap items-center gap-4 text-xs text-slate-500">
                <div className="flex items-center gap-2">
                  <span className="inline-block h-2.5 w-2.5 rounded-full bg-slate-900" />
                  Scenario
                </div>
                <div className="flex items-center gap-2">
                  <span className="inline-block h-2.5 w-2.5 rounded-full bg-slate-500" />
                  Baseline
                </div>
                <div>{incident?.number ?? "N/A"} · {currentScenario.title}</div>
              </div>
            </div>

            <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-3">
              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">Baseline Peak</div>
                <div className="mt-1 text-2xl font-semibold">{prediction.baseline_forecast.peak.toFixed(2)}</div>
              </div>
              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">Scenario Δ Peak</div>
                <div className="mt-1 text-2xl font-semibold">
                  {prediction.comparison.peak_delta >= 0 ? "+" : ""}
                  {prediction.comparison.peak_delta.toFixed(2)}
                </div>
              </div>
              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">Scenario Δ Mean</div>
                <div className="mt-1 text-2xl font-semibold">
                  {prediction.comparison.mean_delta >= 0 ? "+" : ""}
                  {prediction.comparison.mean_delta.toFixed(2)}
                </div>
              </div>
            </div>

            <div className="mt-4 rounded-2xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700">
              <div className="font-medium">Baseline vs Scenario</div>
              <div className="mt-2 grid grid-cols-1 gap-2 md:grid-cols-2">
                <div>Baseline trend: {prediction.comparison.baseline_trend}</div>
                <div>Scenario trend: {prediction.comparison.scenario_trend}</div>
                <div>Confidence delta: {prediction.comparison.confidence_delta >= 0 ? "+" : ""}
                  {prediction.comparison.confidence_delta.toFixed(2)}
                </div>
                <div>Selected incident: {incident?.number ?? "N/A"}</div>
              </div>
            </div>
          </ControlSection>

          <ControlSection title="Model Families" subtitle="The runtime components that produced the predictive analysis.">
            <div className="mb-4 rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div className="text-xs uppercase tracking-wide text-slate-400">Best signal / risk / confidence</div>
              <div className="mt-2 grid grid-cols-1 gap-3 md:grid-cols-3">
                <div className="rounded-xl bg-white px-3 py-2">
                  <div className="text-[11px] uppercase tracking-wide text-slate-400">Best signal</div>
                  <div className="font-medium text-slate-800">{bestModelFamily?.family ?? "n/a"}</div>
                </div>
                <div className="rounded-xl bg-white px-3 py-2">
                  <div className="text-[11px] uppercase tracking-wide text-slate-400">Risk band</div>
                  <div className="font-medium text-slate-800">{bestModelFamily?.risk ?? "n/a"}</div>
                </div>
                <div className="rounded-xl bg-white px-3 py-2">
                  <div className="text-[11px] uppercase tracking-wide text-slate-400">Confidence</div>
                  <div className="font-medium text-slate-800">{Math.round((bestModelFamily?.confidence ?? 0) * 100)}%</div>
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
                  <div key={family?.family} className="rounded-2xl border border-slate-200 bg-white p-4">
                    <div className="flex items-center justify-between gap-2">
                      <div className="font-medium text-slate-800">{family?.family}</div>
                      <div className="rounded-full bg-slate-100 px-2 py-1 text-[11px] uppercase tracking-wide text-slate-500">
                        {family?.version}
                      </div>
                    </div>
                    <div className="mt-2 text-sm text-slate-600">{family?.summary}</div>
                    <div className="mt-3 grid grid-cols-2 gap-2 text-xs text-slate-500">
                      <div className="rounded-lg bg-slate-50 px-3 py-2">
                        <div className="uppercase tracking-wide text-slate-400">State</div>
                        <div className="font-medium text-slate-700">{family?.state ?? "n/a"}</div>
                      </div>
                      <div className="rounded-lg bg-slate-50 px-3 py-2">
                        <div className="uppercase tracking-wide text-slate-400">Confidence</div>
                        <div className="font-medium text-slate-700">{Math.round((family?.confidence ?? 0) * 100)}%</div>
                      </div>
                      <div className="rounded-lg bg-slate-50 px-3 py-2">
                        <div className="uppercase tracking-wide text-slate-400">Score</div>
                        <div className="font-medium text-slate-700">{(family?.score ?? 0).toFixed(2)}</div>
                      </div>
                      <div className="rounded-lg bg-slate-50 px-3 py-2">
                        <div className="uppercase tracking-wide text-slate-400">Active</div>
                        <div className="font-medium text-slate-700">Yes</div>
                      </div>
                    </div>
                  </div>
                ))}
            </div>
          <div className="mt-4 rounded-2xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-600">
            Coverage: {(modelBreakdown?.coverage ?? []).join(", ") || "markov, monte_carlo, lstm, chaos"}
          </div>
        </ControlSection>

        <ControlSection title="Anomaly Summary" subtitle="Prediction and swarm confidence are summarized before the forecast is acted on.">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Prediction Level</div>
              <div className="mt-1 text-2xl font-semibold">{anomalySummary?.prediction?.level ?? "n/a"}</div>
            </div>
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Prediction Score</div>
              <div className="mt-1 text-2xl font-semibold">{formatMetric(anomalySummary?.prediction?.score)}</div>
            </div>
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Swarm Advisory</div>
              <div className="mt-1 text-2xl font-semibold">{anomalySummary?.swarm?.advisory_only ? "yes" : "no"}</div>
            </div>
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Risk Level</div>
              <div className="mt-1 text-2xl font-semibold">{anomalySummary?.risk_level ?? "n/a"}</div>
            </div>
          </div>
          <div className="mt-4 rounded-2xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-600">
            Signals: {anomalySummary?.signals?.join(" · ") || "n/a"}
          </div>
        </ControlSection>

        <ControlSection title="Predictive Insight" subtitle="LSTM, entropy, and chaos forecasts turned into proactive guidance.">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Risk Score</div>
              <div className="mt-1 text-2xl font-semibold">{formatMetric(predictiveInsight?.risk_score)}</div>
            </div>
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Entropy Forecast</div>
              <div className="mt-1 text-2xl font-semibold">{formatMetric(predictiveInsight?.entropy_forecast)}</div>
            </div>
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Chaos Score</div>
              <div className="mt-1 text-2xl font-semibold">{formatMetric(predictiveInsight?.chaos_score)}</div>
            </div>
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Proactive Action</div>
              <div className="mt-1 text-2xl font-semibold">{predictiveInsight?.proactive_action ?? "monitor"}</div>
            </div>
          </div>
          <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-3">
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div className="text-xs uppercase tracking-wide text-slate-400">Classification</div>
              <div className="mt-1 text-sm font-semibold text-slate-800">{predictiveInsight?.classification ?? "n/a"}</div>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div className="text-xs uppercase tracking-wide text-slate-400">Advisory Only</div>
              <div className="mt-1 text-sm font-semibold text-slate-800">{predictiveInsight?.advisory_only ? "yes" : "no"}</div>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div className="text-xs uppercase tracking-wide text-slate-400">LSTM Load</div>
              <div className="mt-1 text-sm font-semibold text-slate-800">{formatMetric(predictiveInsight?.predicted_load)}</div>
            </div>
          </div>
          <div className="mt-4 rounded-2xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-600">
            Signals: {predictiveInsight?.signals?.join(" · ") || "n/a"}
          </div>
        </ControlSection>

        <ControlSection title="Forecast Horizon" subtitle="Step-by-step outlook from the predictive engine.">
          <ControlTimeline items={forecastTimeline} />
        </ControlSection>

          <ControlSection title="Ranked Scenarios" subtitle="The system’s top recommendations for this incident.">
            <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
              {prediction.ranked_scenarios.slice(0, 3).map((scenario) => (
                <ControlDecisionCard
                  key={scenario.scenario_code}
                  title={scenario.title}
                  why={[`Score ${scenario.score.toFixed(2)}`, `Confidence ${Math.round(scenario.confidence * 100)}%`]}
                  impact={[scenario.expected_impact]}
                  confidence={Math.round(scenario.confidence * 100)}
                  risk={scenario.risk}
                  consequence={scenario.recommended_action}
                />
              ))}
            </div>
          </ControlSection>

          <ControlSection title="Advisory" subtitle="The ranked recommendation for the operator.">
            <ControlDecisionCard
              title={prediction.advisory.recommended_action}
              why={[
                `Root incident ${prediction.advisory.root_incident}`,
                `Priority order: ${prediction.advisory.priority_order.join(" → ")}`,
                "Simulation and topology are already resolved against this incident.",
              ]}
              impact={[prediction.advisory.expected_impact]}
              confidence={Math.round(prediction.forecast.confidence * 100)}
              risk={prediction.advisory.risk}
              consequence="Use the advisory as the starting point, then simulate before approval when risk is medium or high."
            />
            <div className="mt-4 rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div className="text-sm font-medium text-slate-700">Shadow AI Plan</div>
              <div className="mt-2 grid grid-cols-1 gap-2 md:grid-cols-3">
                <div className="rounded-xl bg-white px-3 py-2">
                  <div className="text-[11px] uppercase tracking-wide text-slate-400">Action</div>
                  <div className="font-medium text-slate-800">{prediction.shadow_ai_plan.action}</div>
                </div>
                <div className="rounded-xl bg-white px-3 py-2">
                  <div className="text-[11px] uppercase tracking-wide text-slate-400">Root Node</div>
                  <div className="font-medium text-slate-800">{prediction.shadow_ai_plan.root_node ?? "n/a"}</div>
                </div>
                <div className="rounded-xl bg-white px-3 py-2">
                  <div className="text-[11px] uppercase tracking-wide text-slate-400">Advisory Only</div>
                  <div className="font-medium text-slate-800">{prediction.shadow_ai_plan.advisory_only ? "yes" : "no"}</div>
                </div>
              </div>
              <div className="mt-3 text-sm text-slate-600">{prediction.shadow_ai_plan.reason}</div>
            </div>
            <div className="mt-4 rounded-2xl border border-slate-200 bg-white p-4">
              <div className="text-sm font-medium text-slate-700">Hybrid Reasoning</div>
              <div className="mt-2 grid grid-cols-1 gap-2 md:grid-cols-3">
                <div className="rounded-xl bg-slate-50 px-3 py-2">
                  <div className="text-[11px] uppercase tracking-wide text-slate-400">Dominant Node</div>
                  <div className="font-medium text-slate-800">{hybridReasoning?.graph_summary?.dominant_node ?? "n/a"}</div>
                </div>
                <div className="rounded-xl bg-slate-50 px-3 py-2">
                  <div className="text-[11px] uppercase tracking-wide text-slate-400">Action</div>
                  <div className="font-medium text-slate-800">{hybridReasoning?.recommendation?.action ?? "n/a"}</div>
                </div>
                <div className="rounded-xl bg-slate-50 px-3 py-2">
                  <div className="text-[11px] uppercase tracking-wide text-slate-400">Approval Required</div>
                  <div className="font-medium text-slate-800">{hybridReasoning?.semantic?.safety?.approval_required ? "yes" : "no"}</div>
                </div>
                <div className="rounded-xl bg-slate-50 px-3 py-2">
                  <div className="text-[11px] uppercase tracking-wide text-slate-400">CMDB Source</div>
                  <div className="font-medium text-slate-800">{hybridReasoning?.recommendation?.cmdb_source ?? cmdbSource}</div>
                </div>
              </div>
              <div className="mt-3 rounded-2xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700">
                <div className="font-medium">CMDB-aware reasoning</div>
                <div className="mt-2">{hybridReasoning?.recommendation?.business_value ?? "No business value returned yet."}</div>
                <div className="mt-2">{hybridReasoning?.recommendation?.why_this_matters ?? "No CMDB impact summary returned yet."}</div>
              </div>
              <div className="mt-3 text-sm text-slate-600">{hybridReasoning?.semantic?.explanation ?? "Hybrid reasoning is running in shadow mode."}</div>
            </div>
          </ControlSection>

          <ControlSection title="Simulation Result" subtitle="The digital twin comparison for the selected scenario.">
            <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">Incident Reduction</div>
                <div className="mt-1 text-2xl font-semibold">
                  {formatMetric(prediction.simulation.metrics.incident_reduction)}
                </div>
              </div>
              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">SLA Improvement</div>
                <div className="mt-1 text-2xl font-semibold">{formatMetric(prediction.simulation.metrics.sla_improvement)}</div>
              </div>
              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">Policy False Actions</div>
                <div className="mt-1 text-2xl font-semibold">{formatMetric(prediction.simulation.metrics.false_actions)}</div>
              </div>
            </div>
          </ControlSection>

          <ControlSection title="Topology Hints" subtitle="Why the forecast moved the way it did.">
            <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">Best Interventions</div>
                <div className="mt-3 space-y-2">
                  {(topologyHints?.best_interventions ?? []).slice(0, 4).map((item) => (
                    <div key={item.node} className="rounded-xl border border-slate-200 bg-white p-3 text-sm">
                      <div className="font-medium">{item.node}</div>
                      <div className="mt-1 text-slate-600">Score {item.intervention_score.toFixed(2)} · Gain {item.learned_gain.toFixed(2)} · Observations {item.observations}</div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">Hidden Dependencies</div>
                <div className="mt-3 space-y-2">
                  {(topologyHints?.hidden_dependencies ?? []).slice(0, 4).map((item) => (
                    <div key={`${item.source}-${item.target}`} className="rounded-xl border border-slate-200 bg-white p-3 text-sm">
                      <div className="font-medium">{item.source} → {item.target}</div>
                      <div className="mt-1 text-slate-600">Weight {item.weight.toFixed(2)} · Shared incidents {item.shared_incidents}</div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </ControlSection>

          <ControlSection title="Predictive Replay" subtitle="Previously run incident-scoped scenarios for this anchor.">
            <div className="space-y-3">
          {history.length === 0 ? (
            <div className="text-sm text-slate-500">No predictive runs stored yet.</div>
          ) : (
            history.map((run) => (
                  <div key={run.id} className="rounded-2xl border border-slate-200 bg-white p-4">
                    <button
                      type="button"
                      onClick={() => {
                        setPrediction(run);
                        setScenarioCode(run.scenario_code as (typeof scenarioPresets)[number]["code"]);
                        setScenarioDescription(run.scenario_description ?? "");
                        setSteps(run.forecast.points.length);
                      }}
                      className="w-full text-left"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="font-medium">{run.scenario_code}</div>
                        <div className="text-xs text-slate-500">{new Date(run.created_at).toLocaleString()}</div>
                      </div>
                      <div className="mt-2 flex flex-wrap gap-2 text-[11px] uppercase tracking-wide">
                        <span className="rounded-full border border-slate-200 bg-slate-50 px-2 py-1 text-slate-600">
                          Classified as {displayScenarioName(run.scenario_code)}
                        </span>
                        {run.scenario_description ? (
                          <span className="rounded-full border border-slate-200 bg-slate-50 px-2 py-1 text-slate-600">
                            From text
                          </span>
                        ) : null}
                      </div>
                <div className="mt-2 grid grid-cols-1 gap-2 text-sm text-slate-600 md:grid-cols-3">
                  <div>Trend: {run.forecast.trend}</div>
                  <div>Peak: {run.forecast.peak.toFixed(2)}</div>
                  <div>Confidence: {Math.round(run.forecast.confidence * 100)}%</div>
                </div>
                {run.scenario_description ? (
                  <div className="mt-2 rounded-xl border border-slate-200 bg-slate-50 p-3 text-xs text-slate-600">
                    {run.scenario_description}
                  </div>
                ) : null}
              </button>
                    <div className="mt-3 flex justify-end">
                      <button
                        type="button"
                        onClick={() => navigate(`/predictive-runs/${encodeURIComponent(run.id)}`)}
                        className="rounded-xl border border-slate-200 px-3 py-2 text-xs font-medium text-slate-700 transition hover:bg-slate-50"
                      >
                        Open in Replay
                      </button>
                    </div>
                    <div className="mt-4">
                      <ControlTimeline
                        items={(run.baseline_forecast.points ?? []).slice(0, 3).map((point) => {
                          const scenarioPoint = run.forecast.points[point.step - 1];
                          const delta = (scenarioPoint?.value ?? point.value) - point.value;
                          return {
                            id: `${run.id}-replay-${point.step}`,
                            title: `Step ${point.step}`,
                            detail: `Baseline ${point.value.toFixed(2)} · Scenario ${(scenarioPoint?.value ?? point.value).toFixed(2)} · Δ ${delta >= 0 ? "+" : ""}${delta.toFixed(2)}`,
                            tone: "neutral",
                          };
                        })}
                      />
                    </div>
                  </div>
                ))
              )}
            </div>
          </ControlSection>
        </>
      ) : (
        <ControlSection title="Forecast Comparison" subtitle="Run the predictive engine to compare scenarios.">
          <div className="text-sm text-slate-500">
            Select an incident, choose a scenario, and run the predictive comparison.
          </div>
        </ControlSection>
      )}

      {prediction ? (
        <ControlSection title="Business Impact" subtitle="What this forecast means for customer pain, team effort, and the value of acting now.">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Customer risk</div>
              <div className="mt-1 text-lg font-semibold">{businessImpact?.customerRisk ?? "n/a"}</div>
              <div className="mt-2 text-sm text-slate-600">
                Higher risk means the forecast is more likely to affect customers and create support work.
              </div>
            </div>
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Workload</div>
              <div className="mt-1 text-lg font-semibold">{businessImpact?.workload ?? "n/a"}</div>
              <div className="mt-2 text-sm text-slate-600">
                More staffing usually means more coordination cost, but also more protection against a growing incident.
              </div>
            </div>
            <div className="rounded-2xl border bg-white p-4">
              <div className="text-sm text-slate-500">Expected impact</div>
              <div className="mt-1 text-lg font-semibold">{businessImpact?.expectedImpact ?? "n/a"}</div>
              <div className="mt-2 text-sm text-slate-600">{businessImpact?.businessValue ?? "Run a forecast to see the business value."}</div>
            </div>
          </div>
        </ControlSection>
      ) : null}
    </ControlPageFrame>
  );
}
