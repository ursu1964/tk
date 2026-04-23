import { useEffect, useState } from "react";
import { ControlDecisionCard, ControlPageFrame, ControlSection, ControlTimeline, EventStreamPanel, SimulationModal } from "../components/control";
import ChapterCoachCard from "../components/shared/ChapterCoachCard";
import { getAnalyticsSummary, getObservabilityStatus } from "../api/analytics";
import { getEventStream } from "../api/events";
import { getReportPreview, runSimulation, testSimulationPolicy } from "../api/reports";
import type { ControlTimelineItem } from "../control/contracts";
import type { AnalyticsSummary, ObservabilityStatus } from "../types/analytics";
import type { EventStreamItem } from "../api/events";
import type { ReportPack, SimulationRun, SimulationPolicyTest } from "../types/report";

const workflowScenarios = [
  {
    code: "cascade_failure",
    title: "Cascade Failure",
    summary: "DB latency is propagating into API and payments.",
    consequence: "Act now or the blast radius grows.",
    phase: "triage",
  },
  {
    code: "silent_degradation",
    title: "Silent Degradation",
    summary: "Entropy is drifting without a loud alert.",
    consequence: "Validate the trend before the next incident wave.",
    phase: "observe",
  },
  {
    code: "false_positive_storm",
    title: "False-Positive Storm",
    summary: "Many advisories, but only a few are worth action.",
    consequence: "Prioritize the top recommendation and ignore noise.",
    phase: "prioritize",
  },
] as const;

const simulationRequest = {
  scenario_code: "cascade_failure",
  steps: 10,
  chaos_intensity: 0.5,
};

export default function OperatorWorkflowPage() {
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [observability, setObservability] = useState<ObservabilityStatus | null>(null);
  const [report, setReport] = useState<ReportPack | null>(null);
  const [events, setEvents] = useState<EventStreamItem[]>([]);
  const [selectedScenario, setSelectedScenario] = useState<(typeof workflowScenarios)[number]["code"]>("cascade_failure");
  const [selectedAction, setSelectedAction] = useState<string | null>(null);
  const [simulation, setSimulation] = useState<SimulationRun | null>(null);
  const [policyTest, setPolicyTest] = useState<SimulationPolicyTest | null>(null);
  const [showSimulation, setShowSimulation] = useState(false);
  const [decisionState, setDecisionState] = useState<"pending" | "approved" | "rejected">("pending");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const [analyticsData, observabilityData, reportData, eventData] = await Promise.all([
          getAnalyticsSummary(),
          getObservabilityStatus(),
          getReportPreview("7d"),
          getEventStream(12),
        ]);
        setAnalytics(analyticsData);
        setObservability(observabilityData);
        setReport(reportData);
        setEvents(eventData);
        setSelectedAction(reportData.recommended_actions[0] ?? null);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load operator workflow");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, []);

  async function handleSimulate() {
    try {
      const request = { ...simulationRequest, scenario_code: selectedScenario };
      const [run, test] = await Promise.all([runSimulation(request), testSimulationPolicy(request)]);
      setSimulation(run);
      setPolicyTest(test);
      setShowSimulation(true);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to simulate operator workflow");
    }
  }

  if (loading) return <div className="p-6">Loading operator workflow...</div>;
  if (error) return <div className="p-6 text-red-600">Failed to load operator workflow: {error}</div>;
  if (!analytics || !observability || !report) return <div className="p-6">No workflow data available.</div>;

  const selected = workflowScenarios.find((item) => item.code === selectedScenario) ?? workflowScenarios[0];
  const entropy = observability.chaos;
  const phaseTone =
    selected.phase === "triage" ? "warning" : selected.phase === "prioritize" ? "watch" : "stable";

  const timeline: ControlTimelineItem[] = [
    {
      id: "observe",
      title: "Observe",
      detail: "Read the system state and confirm the current signal.",
      tone: "stable" as const,
      timestamp: "Step 1",
    },
    {
      id: "triage",
      title: "Triage",
      detail: "Identify the top advisory and related blast radius.",
      tone: selectedScenario === "cascade_failure" ? "warning" : "watch",
      timestamp: "Step 2",
    },
    {
      id: "simulate",
      title: "Simulate",
      detail: "Use the twin before approving medium or high-risk actions.",
      tone: simulation ? "stable" : "watch",
      timestamp: "Step 3",
    },
    {
      id: "decide",
      title: "Decide",
      detail: `Current state: ${decisionState}`,
      tone: decisionState === "approved" ? "stable" : decisionState === "rejected" ? "critical" : "neutral",
      timestamp: "Step 4",
    },
  ];

  return (
    <ControlPageFrame
      title="Operator Workflow"
      subtitle="A control surface for situation, impact, recommendation, confidence, and consequence."
      stateLabel={selected.title}
      stateTone={phaseTone}
      kpis={[
        { label: "Situation", value: entropy > 2 ? "Critical" : "Controlled", hint: "Current operating state" },
        { label: "Impact", value: `Pressure ${observability.latest_pressure.toFixed(1)}`, hint: "Effect on workload" },
        { label: "Confidence", value: `${Math.max(65, 92 - Math.round(entropy * 10))}%`, hint: "Advisory confidence" },
        { label: "Consequence", value: selected.consequence, hint: "What happens next" },
      ]}
    >
      <ControlSection title="Workflow State" subtitle="Operators should always know where they are in the decision loop.">
        <ControlTimeline items={timeline} />
      </ControlSection>

      <ControlSection title="Scenario Selector" subtitle="Choose the operational shape before simulating the action.">
        <ChapterCoachCard
          title="How to choose a workflow scenario"
          example="A customer-facing service starts failing in one corner of the stack, so you pick a cascade scenario to practice containment under pressure."
          mistake="Using the wrong scenario type and learning the wrong lesson."
          nextStep="After simulation, compare the chosen path with the event stream and decision surface."
        />
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
          {workflowScenarios.map((scenario) => {
            const active = scenario.code === selectedScenario;
            return (
              <button
                key={scenario.code}
                type="button"
                onClick={() => {
                  setSelectedScenario(scenario.code);
                  setSimulation(null);
                  setPolicyTest(null);
                  setShowSimulation(false);
                  setDecisionState("pending");
                }}
                className={`rounded-2xl border p-4 text-left transition ${
                  active ? "border-slate-900 bg-slate-50" : "hover:bg-slate-50"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <div className="font-semibold">{scenario.title}</div>
                  <div className="text-xs text-slate-500 uppercase tracking-wide">{scenario.phase}</div>
                </div>
                <div className="mt-2 text-sm text-slate-600">{scenario.summary}</div>
                <div className="mt-3 text-sm text-slate-700">{scenario.consequence}</div>
              </button>
            );
          })}
        </div>
      </ControlSection>

      <ControlSection title="Decision Surface" subtitle="A single recommended action with explanation, impact, risk, and consequence.">
        <ControlDecisionCard
          title={selectedAction ?? "No recommendation available"}
          why={[
            "Entropy and pressure are moving together",
            "Related systems show the same instability pattern",
            "Simulation is available before approval",
          ]}
          impact={[
            `↓ entropy ${Math.max(5, 40 - Math.round(entropy * 5))}%`,
            `↓ incidents ${Math.max(1, Math.round(analytics.total_open_incidents / 4))}`,
            `↓ blast radius ${selectedScenario === "false_positive_storm" ? "focus on top 2 actions" : "contain propagation"}`,
          ]}
          confidence={Math.max(65, 92 - Math.round(entropy * 10))}
          risk={entropy > 2 ? "Medium" : "Low"}
          consequence={selected.consequence}
          actions={[
            {
              label: "Simulate",
              tone: "secondary",
              onClick: () => void handleSimulate(),
            },
            {
              label: "Approve",
              tone: "primary",
              disabled: entropy > 1.5 && !simulation,
              onClick: () => setDecisionState("approved"),
            },
            {
              label: "Reject",
              tone: "secondary",
              onClick: () => setDecisionState("rejected"),
            },
          ]}
          footer={
            <div className="space-y-4">
              <div className="rounded-2xl border border-border bg-bg p-4 text-sm text-slate-100">
                <div className="text-slate-400">Decision state</div>
                <div className="mt-1 text-lg font-semibold capitalize">{decisionState}</div>
                {entropy > 1.5 && !simulation ? (
                  <div className="mt-2 text-amber-300">Simulation required before approval.</div>
                ) : (
                  <div className="mt-2 text-slate-300">Approval is available once the twin is validated.</div>
                )}
              </div>

              {policyTest ? (
                <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
                  <div className="rounded-2xl border p-3 text-sm">
                    <div className="text-slate-500">Policy Incident Reduction</div>
                    <div className="mt-1 text-xl font-semibold">{String(policyTest.metrics.incident_reduction ?? "n/a")}</div>
                  </div>
                  <div className="rounded-2xl border p-3 text-sm">
                    <div className="text-slate-500">Policy SLA Improvement</div>
                    <div className="mt-1 text-xl font-semibold">{String(policyTest.metrics.sla_improvement ?? "n/a")}</div>
                  </div>
                  <div className="rounded-2xl border p-3 text-sm">
                    <div className="text-slate-500">False Actions</div>
                    <div className="mt-1 text-xl font-semibold">{String(policyTest.metrics.false_actions ?? "n/a")}</div>
                  </div>
                </div>
              ) : null}
            </div>
          }
        />
      </ControlSection>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <ControlSection title="Live Event Stream" subtitle="What is changing right now.">
          <EventStreamPanel
            events={events.map((event) => ({
              event_type: event.event_type,
              timestamp: `${new Date(event.timestamp).toLocaleString()} · ${event.environment}`,
              status: event.status,
            }))}
          />
        </ControlSection>

        <ControlSection title="Operator Context" subtitle="The current advisory context in one place.">
          <div className="space-y-4">
            <div className="rounded-2xl border border-border bg-bg p-4 text-slate-100">
              <div className="text-xs uppercase tracking-[0.3em] text-slate-400">Current focus</div>
              <div className="mt-2 text-xl font-semibold">{selected.title}</div>
              <div className="mt-2 text-sm text-slate-300">{selected.summary}</div>
            </div>

            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">Open incidents</div>
                <div className="mt-1 text-3xl font-bold">{analytics.total_open_incidents}</div>
              </div>
              <div className="rounded-2xl border p-4">
                <div className="text-sm text-slate-500">Active advisories</div>
                <div className="mt-1 text-3xl font-bold">{report.recommended_actions.length}</div>
              </div>
            </div>
          </div>
        </ControlSection>
      </div>

      <SimulationModal
        open={showSimulation}
        result={
          simulation
            ? {
                incidentReduction: String(simulation.metrics.incident_reduction ?? "n/a"),
                slaImprovement: String(simulation.metrics.sla_improvement ?? "n/a"),
                horizonSteps: simulation.history.length,
                note: `Scenario: ${selected.title}`,
              }
            : null
        }
        onClose={() => setShowSimulation(false)}
      />
    </ControlPageFrame>
  );
}
