import { useEffect, useMemo, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { ControlSection } from "../components/control";
import Header from "../components/layout/Header";
import ChapterCoachCard from "../components/shared/ChapterCoachCard";
import WorkflowGuide from "../components/shared/WorkflowGuide";
import TopologyGraph from "../components/graph/TopologyGraph";
import TopologyHeatmap from "../components/graph/TopologyHeatmap";
import ScenarioBuilder from "../components/scenario/ScenarioBuilder";
import { getIncident, listIncidents } from "../api/incidents";
import { getTopologySummary } from "../api/topology";
import { runAnalysis } from "../api/reports";
import { predictFusionAction, predictRootCause } from "../api/gnn";
import type { TopologySummary } from "../types/topology";
import type { GnnFusionPrediction, GnnPrediction } from "../types/gnn";
import type { IncidentRead } from "../types/incident";
import type { ActionCenterAnalysis } from "../types/report";

function buildGraphPayload(summary: TopologySummary | null, scenario: string, incidentId: string | null) {
  if (!summary) {
    return { anchor_incident_id: incidentId, scenario, nodes: [], edges: [] };
  }
  const nodes = Object.entries(summary.base_chaos).map(([nodeId, baseChaos]) => ({
    node_id: nodeId,
    kind: nodeId.split(":")[0] ?? "node",
    features: {
      base_chaos: baseChaos,
      effective_chaos: summary.effective_chaos[nodeId] ?? 0,
    },
  }));
  const edges = Object.entries(summary.graph).flatMap(([source, targets]) =>
    targets.map((target) => ({
      source,
      target,
      weight: summary.effective_chaos[source] ?? 0.5,
    })),
  );
  return { anchor_incident_id: incidentId, scenario, nodes, edges };
}

export default function AnalysisBuilderPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const queryIncidentId = searchParams.get("incidentId");
  const [summary, setSummary] = useState<TopologySummary | null>(null);
  const [incidents, setIncidents] = useState<IncidentRead[]>([]);
  const [incidentId, setIncidentId] = useState<string | null>(queryIncidentId);
  const [scenario, setScenario] = useState("Restart the database first, then scale the API if pressure remains high.");
  const [prediction, setPrediction] = useState<GnnPrediction | null>(null);
  const [fusion, setFusion] = useState<GnnFusionPrediction | null>(null);
  const [question, setQuestion] = useState("What is the safest next action for this topology and ticket?");
  const [analysis, setAnalysis] = useState<ActionCenterAnalysis | null>(null);
  const [asking, setAsking] = useState(false);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [refreshedAt, setRefreshedAt] = useState<Date>(new Date());
  const selectedIncidentIdRef = useRef<string | null>(queryIncidentId);

  useEffect(() => {
    if (queryIncidentId) {
      selectedIncidentIdRef.current = queryIncidentId;
      setIncidentId(queryIncidentId);
    }
  }, [queryIncidentId]);

  useEffect(() => {
    let timer: number | undefined;

    async function load() {
      try {
        setLoading(true);
        const [topology, incidentRows] = await Promise.all([getTopologySummary(), listIncidents(12, 0)]);
        setSummary(topology);
        const currentIncidentId = selectedIncidentIdRef.current;
        const nextIncidentId =
          currentIncidentId && incidentRows.some((incident) => incident.sys_id === currentIncidentId)
            ? currentIncidentId
            : incidentRows[0]?.sys_id ?? null;
        selectedIncidentIdRef.current = nextIncidentId;
        setIncidentId(nextIncidentId);
        if (nextIncidentId) {
          const selectedIncident = incidentRows.find((incident) => incident.sys_id === nextIncidentId);
          if (selectedIncident) {
            setIncidents(incidentRows);
          } else {
            try {
              const detail = await getIncident(nextIncidentId);
              setIncidents([detail, ...incidentRows.filter((incident) => incident.sys_id !== nextIncidentId)]);
            } catch {
              setIncidents(incidentRows);
            }
          }
        } else {
          setIncidents(incidentRows);
        }
        setAnalysis(null);
        setError(null);
        setRefreshedAt(new Date());
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load analysis builder");
      } finally {
        setLoading(false);
      }
    }

    void load();
    timer = window.setInterval(() => void load(), 30000);
    return () => {
      if (timer) window.clearInterval(timer);
    };
  }, [queryIncidentId]);

  const graphPayload = useMemo(() => buildGraphPayload(summary, scenario, incidentId), [summary, scenario, incidentId]);
  const selectedIncident = useMemo(
    () => incidents.find((incident) => incident.sys_id === incidentId) ?? null,
    [incidentId, incidents],
  );
  const graphMetrics = useMemo(() => {
    const nodeCount = summary?.node_count ?? 0;
    const edgeCount = summary ? Object.values(summary.graph).reduce((total, targets) => total + targets.length, 0) : 0;
    const maxChaos = summary ? Math.max(...Object.values(summary.effective_chaos), 0) : 0;
    return { nodeCount, edgeCount, maxChaos };
  }, [summary]);

  async function handleRun(nextScenario: string) {
    try {
      setRunning(true);
      setScenario(nextScenario);
      const result = await predictRootCause({
        anchor_incident_id: incidentId,
        scenario: nextScenario,
        nodes: graphPayload.nodes,
        edges: graphPayload.edges,
      });
      const fusionResult = await predictFusionAction({
        anchor_incident_id: incidentId,
        scenario: nextScenario,
        nodes: graphPayload.nodes,
        edges: graphPayload.edges,
      });
      setPrediction(result);
      setFusion(fusionResult);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run GNN analysis");
    } finally {
      setRunning(false);
    }
  }

  async function handleAsk() {
    if (!incidentId) return;
    try {
      setAsking(true);
      const result = await runAnalysis({
        incident_id: incidentId,
        analysis_id: null,
        scenario_id: null,
        workspace_id: "analysis-builder",
        workflow_id: "topology-workbench",
        zone: "ANALYSIS",
        pressure: selectedIncident?.priority ?? null,
        chaos_score: graphMetrics.maxChaos,
        instability: graphMetrics.nodeCount > 0 ? graphMetrics.edgeCount / graphMetrics.nodeCount : null,
        signals: [
          `Topology nodes: ${graphMetrics.nodeCount}`,
          `Topology edges: ${graphMetrics.edgeCount}`,
          selectedIncident?.short_description ?? "No incident description",
          ...(summary ? Object.entries(summary.effective_chaos).slice(0, 4).map(([nodeId, chaos]) => `${nodeId}=${chaos.toFixed(2)}`) : []),
        ],
        summary: selectedIncident?.short_description ?? scenario,
        text: question.trim(),
      });
      setAnalysis(result);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run natural language analysis");
    } finally {
      setAsking(false);
    }
  }

  if (loading) {
    return <div className="p-6">Loading analysis builder...</div>;
  }

  if (error && !summary) {
    return <div className="p-6 text-red-600">Failed to load analysis builder: {error}</div>;
  }

  return (
    <div className="page-frame" style={{ display: "grid", gap: "1.5rem" }}>
      <Header
        title="Analysis Builder"
        subtitle="Graph-driven topology analysis, scenario simulation, and root-cause preview."
        eyebrow="Analysis and scenario workbench"
      />
      <div className="rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">
        Start by anchoring the graph to a ticket, then run a scenario or ask a question to see how the dependency path changes.
      </div>

      <WorkflowGuide
        title="How to use Analysis Builder"
        intro="Use this page when you want graph-based reasoning about a ticket or a service path."
        steps={[
          { title: "Anchor the graph", detail: "Pick the incident that should sit at the center of the analysis." },
          { title: "Read the topology", detail: "Inspect the nodes, edges, and dependency heatmap to find the likely propagation path." },
          { title: "Run a question", detail: "Ask for the safest next action or a root-cause hint once the graph is loaded." },
        ]}
        links={[
          { label: "Open Incident Analysis", to: "/incident-analysis" },
          { label: "Open Forecasting", to: "/forecasting" },
          { label: "Open Action Center", to: "/action-center" },
        ]}
        footer="This is the best page when the incident feels like a dependency problem instead of a single-ticket problem."
      />

      <ControlSection
        title="What the graph values mean"
        subtitle="These numbers describe the size of the dependency map, how much pressure is concentrated in it, and what that means in practice."
      >
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Topology nodes</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{graphMetrics.nodeCount}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              Each node is a service, system, or component in the dependency graph. More nodes mean a broader environment to inspect.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Topology edges</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{graphMetrics.edgeCount}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              Edges are the links between nodes. A denser graph means one issue can spread more easily, so propagation risk is higher.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Peak chaos</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{graphMetrics.maxChaos.toFixed(2)}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              This is the hottest point in the graph. Higher values usually mean more stress, more likely propagation, and a stronger need
              to act carefully.
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Selected anchor</div>
            <div className="mt-2 text-2xl font-semibold text-[var(--ink)]">{selectedIncident?.number ?? "N/A"}</div>
            <div className="mt-2 text-sm text-[var(--text-muted)]">
              This is the ticket at the center of the graph. Changing it changes the context for the whole analysis and the recommendations
              that follow.
            </div>
          </div>
        </div>
        <div className="mt-4 rounded-2xl border border-[var(--border)] bg-[var(--surface-soft)] p-4 text-sm text-[var(--text-muted)]">
          In practice, the graph tells you where pressure is concentrated, which dependency is likely to spread the issue, and where to
          intervene first so you reduce blast radius instead of reacting to every node at once.
        </div>
      </ControlSection>

      <section className="surface-card rounded-2xl border bg-white p-5 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <div className="text-sm text-gray-500">Last refreshed</div>
            <div className="font-medium">{refreshedAt.toLocaleTimeString()}</div>
          </div>
          <div className="text-sm text-gray-600">
            {incidents.length} incident anchors available · {summary?.node_count ?? 0} topology nodes
          </div>
        </div>
      </section>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-[2fr_1fr]">
        <TopologyGraph summary={summary} />
        <TopologyHeatmap summary={summary} />
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <div className="space-y-4">
          <ChapterCoachCard
            title="How to use the graph scenario box"
            example="The shared database slows down for a customer-facing tenant, so you test whether a small restart or a smaller blast-radius fix is enough first."
            mistake="Changing the anchor after you already read the answer and forgetting that the story now belongs to a different ticket or tenant."
            nextStep="If the answer points to one hot node, open Topology or Action Center to check whether the fix is safe for customers."
          />
          <ScenarioBuilder initialScenario={scenario} onRun={handleRun} running={running} />
        </div>

        <section className="surface-card rounded-2xl border bg-white p-4 shadow-sm">
          <div className="mb-3">
            <h3 className="text-lg font-semibold">Root Cause Preview</h3>
            <p className="text-sm text-gray-500">Shadow-first GNN output from the current topology snapshot.</p>
          </div>

          {prediction ? (
            <div className="space-y-3">
              <div className="rounded-xl border p-3">
                <div className="text-sm text-gray-500">Recommended root</div>
                <div className="text-xl font-semibold">{prediction.root_node ?? "n/a"}</div>
                <div className="mt-1 text-sm text-gray-600">{prediction.summary}</div>
              </div>
              <div className="rounded-xl border p-3">
                <div className="text-sm text-gray-500">Influence Score</div>
                <div className="text-xl font-semibold">{prediction.influence_score.toFixed(2)}</div>
              </div>
              <div className="rounded-xl border p-3">
                <div className="text-sm text-gray-500">Propagation Path</div>
                <div className="mt-2 flex flex-wrap gap-2">
                  {prediction.propagation_path.map((step) => (
                    <span key={step} className="rounded-full bg-slate-100 px-3 py-1 text-sm">
                      {step}
                    </span>
                  ))}
                </div>
              </div>
              {fusion && (
                <div className="rounded-xl border p-3">
                  <div className="text-sm text-gray-500">Recommended Action</div>
                  <div className="text-xl font-semibold">{fusion.action}</div>
                  <div className="mt-1 text-sm text-gray-600">{fusion.reason}</div>
                  <div className="mt-2 text-sm text-gray-500">
                    Advisory only: {fusion.advisory_only ? "yes" : "no"}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="rounded-xl border border-dashed p-4 text-sm text-gray-500">
              Run a scenario to generate a shadow-first graph prediction.
            </div>
          )}

          <div className="mt-4 rounded-2xl border bg-[var(--surface-soft)] p-4 text-sm text-[var(--text-muted)]">
            <div className="font-semibold text-[var(--text)]">How to read this result</div>
            <div className="mt-1">
              The root node is the component the model thinks is most likely driving the problem. A higher influence score means the model is
              more confident that this node can affect the rest of the graph. The propagation path shows how the issue may spread from one
              dependency to the next.
            </div>
            <div className="mt-2">
              Practical effect: if the recommended action points to a node with a high score, it usually means fixing that one place can
              reduce pressure across several connected services instead of treating each alert separately.
            </div>
          </div>
        </section>
      </div>

      <section className="surface-card rounded-2xl border bg-white p-5 shadow-sm">
        <div className="mb-3">
          <h3 className="text-lg font-semibold">Ask in Natural Language</h3>
          <p className="text-sm text-gray-500">Use the current topology and selected incident as context, then read the answer here.</p>
        </div>
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-[1fr_auto]">
          <div className="space-y-3">
            <ChapterCoachCard
              title="How to ask the graph"
              example="What is causing this customer-facing topology issue in the database path?"
              mistake="Asking for a final answer before anchoring the graph to the right ticket or tenant."
              nextStep="If the response names a node, inspect that node first and then decide whether to forecast or act."
            />
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              rows={4}
              className="w-full rounded-xl border p-3 text-sm outline-none transition focus:border-black"
              placeholder="Ask, for example: What is causing this topology issue?"
            />
            <div className="flex flex-wrap gap-2 text-sm">
              {[
                "What is causing this topology issue?",
                "What is the safest next action?",
                "Which node should I inspect first?",
              ].map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => setQuestion(prompt)}
                  className="button-ghost"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
          <div className="flex flex-col gap-3">
            <button type="button" disabled={asking || !incidentId} onClick={() => void handleAsk()} className="button-primary">
              {asking ? "Analyzing..." : "Ask"}
            </button>
            <Link
              to={incidentId ? `/incident-analysis?incidentId=${encodeURIComponent(incidentId)}` : "/incident-analysis"}
              className="button-secondary"
            >
              Open Ticket Analysis
            </Link>
          </div>
        </div>

        {analysis ? (
          <div className="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-2">
            <div className="rounded-xl border p-4">
              <div className="text-sm text-gray-500">Answer</div>
              <div className="mt-2 text-sm text-gray-700">
                {analysis.dashboard.summary.length > 0 ? analysis.dashboard.summary.join(" ") : "No summary returned."}
              </div>
              <div className="mt-3 text-sm text-gray-600">
                Selected action: <span className="font-semibold text-gray-900">{analysis.selected_action ?? "None"}</span>
              </div>
              <div className="mt-2 text-xs text-gray-500">
                Analysis ID: <span className="font-mono">{analysis.analysis_id}</span>
              </div>
            </div>
            <div className="rounded-xl border p-4">
              <div className="text-sm text-gray-500">Context used</div>
              <div className="mt-2 space-y-2 text-sm text-gray-700">
                <div>Ticket: {selectedIncident?.number ?? incidentId}</div>
                <div>Topology nodes: {graphMetrics.nodeCount}</div>
                <div>Topology edges: {graphMetrics.edgeCount}</div>
                <div>Max chaos: {graphMetrics.maxChaos.toFixed(2)}</div>
              </div>
            </div>
          </div>
        ) : (
          <div className="mt-4 rounded-xl border border-dashed p-4 text-sm text-gray-500">
            Ask a question to generate a structured answer from the topology and ticket context.
          </div>
        )}
      </section>

      <section className="surface-card rounded-2xl border bg-white p-5 shadow-sm">
        <h3 className="text-lg font-semibold">Incident Anchors</h3>
        <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
          {incidents.map((incident) => (
            <button
              key={incident.sys_id}
              type="button"
              onClick={() => {
                selectedIncidentIdRef.current = incident.sys_id;
                setIncidentId(incident.sys_id);
                setSearchParams((current) => {
                  const next = new URLSearchParams(current);
                  next.set("incidentId", incident.sys_id);
                  return next;
                });
                setAnalysis(null);
              }}
              className={`rounded-xl border p-4 text-left transition ${
                incident.sys_id === incidentId ? "border-black bg-gray-50" : "hover:bg-gray-50"
              }`}
            >
              <div className="font-medium">{incident.number}</div>
              <div className="text-sm text-gray-600">{incident.short_description}</div>
              <div className="mt-2 text-xs uppercase tracking-wide text-gray-500">Priority {incident.priority ?? "n/a"}</div>
            </button>
          ))}
        </div>
      </section>
    </div>
  );
}
