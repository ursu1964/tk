import { useEffect, useState } from "react";
import { ControlDecisionCard, ControlPageFrame, ControlSection } from "../components/control";
import SimulationModal from "../components/control/SimulationModal";
import ChapterCoachCard from "../components/shared/ChapterCoachCard";
import StatusPill from "../components/shared/StatusPill";
import WorkflowGuide from "../components/shared/WorkflowGuide";
import { getObservabilityStatus } from "../api/analytics";
import { getReportPreview, runSimulation, testSimulationPolicy } from "../api/reports";
import type { ObservabilityStatus } from "../types/analytics";
import type { ReportPack, SimulationRun, SimulationPolicyTest } from "../types/report";

const defaultRequest = {
  scenario_code: "cascade_failure",
  steps: 10,
  chaos_intensity: 0.5,
};

const scenarioPresets = [
  {
    code: "cascade_failure",
    title: "Cascade Failure",
    time: "14:02",
    load: "High",
    initialEvent: "DB latency spike",
    operatorGoal: "Use simulation to confirm the root cause and stop propagation.",
    goodFlow: "Simulate, then approve the top action once the twin stabilizes.",
    badFlow: "Approve blind or wait too long and let entropy climb.",
  },
  {
    code: "silent_degradation",
    title: "Silent Degradation",
    time: "10:30",
    load: "Low-to-medium",
    initialEvent: "Entropy drift",
    operatorGoal: "Treat low-noise trend shifts as early warnings, not background noise.",
    goodFlow: "Use the trend line and simulation to validate the early advisory.",
    badFlow: "Ignore the drift because no P1 alert has fired yet.",
  },
  {
    code: "false_positive_storm",
    title: "False-Positive Storm",
    time: "16:45",
    load: "Spiky",
    initialEvent: "Event ingestion spike",
    operatorGoal: "Filter noise, prioritize the top two actions, and block low-confidence churn.",
    goodFlow: "Pick the top-ranked advisories only; defer the rest.",
    badFlow: "Treat the whole list as equally urgent and overwhelm the operator.",
  },
] as const;

export default function AdvisoryPage() {
  const [report, setReport] = useState<ReportPack | null>(null);
  const [observability, setObservability] = useState<ObservabilityStatus | null>(null);
  const [selectedAction, setSelectedAction] = useState<string | null>(null);
  const [simulation, setSimulation] = useState<SimulationRun | null>(null);
  const [policyTest, setPolicyTest] = useState<SimulationPolicyTest | null>(null);
  const [showSimulation, setShowSimulation] = useState(false);
  const [decisionState, setDecisionState] = useState<"pending" | "approved" | "rejected">("pending");
  const [selectedScenario, setSelectedScenario] = useState<(typeof scenarioPresets)[number]["code"]>("cascade_failure");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const [reportData, observabilityData] = await Promise.all([getReportPreview("7d"), getObservabilityStatus()]);
        setReport(reportData);
        setObservability(observabilityData);
        setSelectedAction(reportData.recommended_actions[0] ?? null);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load advisory panel");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, []);

  async function handleSimulate() {
    try {
      const request = {
        ...defaultRequest,
        scenario_code: selectedScenario,
      };
      const [run, test] = await Promise.all([runSimulation(request), testSimulationPolicy(request)]);
      setSimulation(run);
      setPolicyTest(test);
      setShowSimulation(true);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to simulate advisory");
    }
  }

  if (loading) return <div className="p-6">Loading advisory panel...</div>;
  if (error) return <div className="p-6 text-red-600">Failed to load advisory panel: {error}</div>;
  if (!report || !observability) return <div className="p-6">No advisory data available.</div>;

  const entropy = observability.chaos;
  const incidents = observability.latest_pressure;
  const currentScenario = scenarioPresets.find((scenario) => scenario.code === selectedScenario) ?? scenarioPresets[0];

  return (
    <ControlPageFrame
      title="Advisory Panel"
      subtitle="What should we do, and what happens if we do it?"
      stateLabel={entropy > 2 ? "Critical" : "Stable"}
      stateTone={entropy > 2 ? "critical" : "stable"}
      kpis={[
        { label: "Situation", value: entropy > 2 ? "Critical entropy" : "Controlled instability" },
        { label: "Impact", value: `Pressure ${incidents.toFixed(1)}` },
        { label: "Confidence", value: `${Math.max(65, 92 - Math.round(entropy * 10))}%` },
        { label: "Consequence", value: selectedAction ? "Reduce blast radius" : "Monitor and learn" },
      ]}
    >
      <WorkflowGuide
        title="How to use Advisory"
        intro="Use this page when you want a recommendation and a quick simulation before approval."
        steps={[
          { title: "Read the recommendation", detail: "Check the live observability input and the report-backed action suggestion." },
          { title: "Pick a scenario", detail: "Choose a failure pattern so you can see how the recommendation behaves." },
          { title: "Simulate first", detail: "Run the scenario, then approve or reject the result with more confidence." },
        ]}
        links={[
          { label: "Open Action Center", to: "/action-center" },
          { label: "Open Forecasting", to: "/forecasting" },
          { label: "Open Command Center", to: "/" },
        ]}
        footer="Advisory is the bridge between raw observability and a decision you can trust."
      />

      <ControlSection title="Where the values come from" subtitle="This page combines live observability, report recommendations, and a scenario you can choose.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Situation</div>
            <div className="mt-1 text-sm text-[var(--text-muted)]">
              Comes from <code>getObservabilityStatus()</code>: chaos, volatility, instability, and latest pressure.
            </div>
            <div className="mt-3">
              <StatusPill label="Live observability" tone="stable" />
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Recommended actions</div>
            <div className="mt-1 text-sm text-[var(--text-muted)]">
              Comes from <code>getReportPreview("7d")</code>. The first action becomes the default selection.
            </div>
            <div className="mt-3">
              <StatusPill label="Report recommendation" tone="warning" />
            </div>
          </div>
          <div className="rounded-2xl border border-[var(--border)] bg-white p-4">
            <div className="text-sm font-semibold text-[var(--text)]">Scenario picker</div>
            <div className="mt-1 text-sm text-[var(--text-muted)]">
              The cards below are manual war-room examples. They are not live data; they help you test what-ifs.
            </div>
            <div className="mt-3">
              <StatusPill label="Manual scenario" tone="neutral" />
            </div>
          </div>
        </div>
      </ControlSection>

      <ControlSection title="War-Room Scenario" subtitle="Pick the failure mode before you simulate the response.">
        <ChapterCoachCard
          title="How to choose a scenario"
          example="The slowdown starts in one place and spreads across a customer-facing path, so you pick a cascade-style scenario to see how well the response holds up."
          mistake="Choosing a scenario that does not match the real shape of the problem."
          nextStep="After simulation, compare the recommendation with the live signal before you approve."
        />
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
          {scenarioPresets.map((scenario) => {
            const active = selectedScenario === scenario.code;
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
                className={`rounded-xl border p-4 text-left transition ${
                  active ? "border-gray-900 bg-gray-50" : "hover:bg-gray-50"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <div className="font-semibold">{scenario.title}</div>
                  <div className="text-xs text-gray-500">{scenario.time}</div>
                </div>
                <div className="mt-2 text-sm text-gray-600">Initial event: {scenario.initialEvent}</div>
                <div className="mt-1 text-sm text-gray-600">System load: {scenario.load}</div>
                <div className="mt-3 space-y-2 text-xs text-gray-600">
                  <div>
                    <span className="font-medium text-gray-700">Good flow:</span> {scenario.goodFlow}
                  </div>
                  <div>
                    <span className="font-medium text-gray-700">Bad flow:</span> {scenario.badFlow}
                  </div>
                </div>
              </button>
            );
          })}
        </div>
        <div className="mt-4 rounded-xl border p-4 text-sm text-gray-700">
          <div className="font-medium">Current scenario</div>
          <div className="mt-1">Time: {currentScenario.time}</div>
          <div className="mt-1">Initial event: {currentScenario.initialEvent}</div>
          <div className="mt-1">Operator goal: {currentScenario.operatorGoal}</div>
        </div>
      </ControlSection>

      <ControlSection title="Decision List" subtitle="Select the action you want the control layer to explain and validate.">
        <div className="space-y-3">
          {report.recommended_actions.slice(0, 3).map((action, index) => (
            <button
              key={action}
              type="button"
              onClick={() => setSelectedAction(action)}
              className={`w-full rounded-xl border p-4 text-left transition ${
                selectedAction === action ? "border-gray-900 bg-gray-50" : "hover:bg-gray-50"
              }`}
            >
              <div className="font-medium">{action}</div>
              <div className="mt-2 grid grid-cols-1 gap-2 text-sm text-gray-700 md:grid-cols-3">
                <div>WHY: entropy spike and correlated failures</div>
                <div>Impact: ↓ entropy {40 - index * 5}% · ↓ incidents {Math.max(1, 3 - index)}</div>
                <div>Risk: {index === 0 ? "Low" : "Medium"}</div>
              </div>
            </button>
          ))}
        </div>
      </ControlSection>

      <ControlDecisionCard
        title={selectedAction ?? "No action selected"}
        why={[
          "This is the top recommended action from the report preview.",
          "The recommendation is paired with observability signals from the backend.",
          "The twin simulation can validate it before approval.",
        ]}
        impact={["Likely lowers entropy", "Likely lowers incident pressure", "Should reduce blast radius if approved"]}
        confidence={Math.max(65, 92 - Math.round(entropy * 10))}
        risk={entropy > 2 ? "Medium" : "Low"}
        consequence={simulation ? "Safe to approve or reject" : "Run simulation before approval"}
        actions={[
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
          { label: "Simulate", tone: "secondary", onClick: () => void handleSimulate() },
        ]}
        footer={
          simulation || policyTest ? (
            <div className="space-y-4">
              <div className="rounded-xl border p-3 text-sm text-gray-700">
                <div className="font-medium text-gray-900">How to use this result</div>
                <div className="mt-1">
                  If the simulation and policy test look good, approve the action. If the numbers look risky, reject
                  it or pick another scenario.
                </div>
              </div>
              {simulation ? (
                <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
                  <div className="rounded-xl border p-3 text-sm">
                    <div className="text-gray-500">Incident Reduction</div>
                    <div className="mt-1 text-xl font-semibold">{String(simulation.metrics.incident_reduction ?? "n/a")}</div>
                  </div>
                  <div className="rounded-xl border p-3 text-sm">
                    <div className="text-gray-500">SLA Improvement</div>
                    <div className="mt-1 text-xl font-semibold">{String(simulation.metrics.sla_improvement ?? "n/a")}</div>
                  </div>
                  <div className="rounded-xl border p-3 text-sm">
                    <div className="text-gray-500">Peak</div>
                    <div className="mt-1 text-xl font-semibold">{String(simulation.metrics.peak ?? "n/a")}</div>
                  </div>
                </div>
              ) : null}

              <div className="rounded-xl border p-3 text-sm">
                <div className="text-gray-500">Decision state</div>
                <div className="mt-1 text-base font-semibold capitalize">{decisionState}</div>
                {entropy > 1.5 && !simulation ? (
                  <div className="mt-1 text-xs text-amber-600">Simulation required before approval.</div>
                ) : null}
              </div>

              <div className="rounded-xl border p-3 text-sm">
                <div className="text-gray-500">Scenario focus</div>
                <div className="mt-1 font-medium">{currentScenario.title}</div>
                <div className="mt-1 text-gray-600">{currentScenario.operatorGoal}</div>
              </div>

              {policyTest ? (
                <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
                  <div className="rounded-xl border p-3 text-sm">
                    <div className="text-gray-500">Policy Incident Reduction</div>
                    <div className="mt-1 text-xl font-semibold">{String(policyTest.metrics.incident_reduction ?? "n/a")}</div>
                  </div>
                  <div className="rounded-xl border p-3 text-sm">
                    <div className="text-gray-500">Policy SLA Improvement</div>
                    <div className="mt-1 text-xl font-semibold">{String(policyTest.metrics.sla_improvement ?? "n/a")}</div>
                  </div>
                  <div className="rounded-xl border p-3 text-sm">
                    <div className="text-gray-500">False Actions</div>
                    <div className="mt-1 text-xl font-semibold">{String(policyTest.metrics.false_actions ?? "n/a")}</div>
                  </div>
                </div>
              ) : null}
            </div>
          ) : null
        }
      />

      <SimulationModal
        open={showSimulation}
        result={
          simulation
            ? {
                incidentReduction: String(simulation.metrics.incident_reduction ?? "n/a"),
                slaImprovement: String(simulation.metrics.sla_improvement ?? "n/a"),
                horizonSteps: Number(simulation.steps ?? defaultRequest.steps),
                note: "Use the twin result before approving medium or high risk actions.",
              }
            : null
        }
        onClose={() => setShowSimulation(false)}
      />

    </ControlPageFrame>
  );
}
