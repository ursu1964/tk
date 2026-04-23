import { ControlDecisionCard, ControlPageFrame, ControlSection } from "../components/control";
import { Link } from "react-router-dom";

type Phase = {
  window: string;
  title: string;
  goal: string;
  mustHave: string[];
  doNot: string[];
  success: string;
};

const phases: Phase[] = [
  {
    window: "Months 0-1",
    title: "Stabilization",
    goal: "System is trusted, predictable, and used daily.",
    mustHave: ["Advisory acceptance ≥ 60%", "Operators rely on the UI", "No major safety incidents"],
    doNot: ["Add ML", "Add swarm", "Expand architecture"],
    success: "Advisory is used as the normal starting point for incident work.",
  },
  {
    window: "Months 2-3",
    title: "Advisory Maturity",
    goal: "Make the advisory engine precise and explainable.",
    mustHave: ["Fewer false positives", "Better thresholds", "Clearer explanations", "Context awareness"],
    doNot: ["Introduce autonomy", "Hide uncertainty", "Add noisy signals"],
    success: "Operators trust the top recommendation quickly.",
  },
  {
    window: "Months 4-6",
    title: "Learning Layer",
    goal: "Run MARL in shadow mode only.",
    mustHave: ["Training on incident history", "Digital twin simulation", "Rule vs MARL comparison"],
    doNot: ["Influence production decisions", "Let MARL execute actions"],
    success: "MARL outperforms rules consistently in shadow comparisons.",
  },
  {
    window: "Months 7-9",
    title: "Assisted Intelligence",
    goal: "Show MARL as a secondary recommendation.",
    mustHave: ["Rule-based primary action", "MARL alternative", "Operator comparison"],
    doNot: ["Let ML override rules", "Remove explainability"],
    success: "Operators increasingly choose the better recommendation.",
  },
  {
    window: "Months 10-12",
    title: "Controlled Autonomy",
    goal: "Optional limited automation for low-risk actions only.",
    mustHave: ["Policy guard", "Kill switch", "Audit logging"],
    doNot: ["DB operations", "Destructive changes", "High-risk automation"],
    success: "Workload drops without increasing incidents.",
  },
];

const metrics = [
  { label: "Current level", value: "Advisory" },
  { label: "Next gate", value: "Shadow MARL" },
  { label: "Current focus", value: "Trust + adoption" },
  { label: "Autonomy", value: "Optional later" },
];

export default function EvolutionRoadmapPage() {
  return (
    <ControlPageFrame
      title="Long-Term Evolution Roadmap"
      subtitle="A controlled 6-12 month expansion plan, not feature growth."
      stateLabel="Roadmap"
      stateTone="watch"
      kpis={metrics}
    >
      <ControlSection title="Core Principle" subtitle="Only add intelligence when the current layer is trusted and valuable.">
        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
          {[
            "Current layer is trusted",
            "Measurable value exists",
            "Operators rely on it",
          ].map((item) => (
            <div key={item} className="rounded-xl border p-4">
              <div className="text-sm text-gray-500">Requirement</div>
              <div className="mt-1 font-medium">{item}</div>
            </div>
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Phase Structure" subtitle="Move only when the previous phase has proven value.">
        <div className="space-y-4">
          {phases.map((phase) => (
            <ControlDecisionCard
              key={phase.window}
              title={`${phase.window} - ${phase.title}`}
              why={[phase.goal]}
              impact={phase.mustHave.map((item) => `Must have: ${item}`)}
              confidence={90}
              risk={phase.window === "Months 10-12" ? "Medium" : "Low"}
              consequence={phase.success}
              footer={
                <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                  <div className="rounded-xl border p-3">
                    <div className="text-sm text-gray-500">Do not add yet</div>
                    <ul className="mt-2 space-y-1 text-sm text-gray-700">
                      {phase.doNot.map((item) => (
                        <li key={item}>- {item}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-xl border p-3">
                    <div className="text-sm text-gray-500">Success signal</div>
                    <div className="mt-2 text-sm text-gray-700">{phase.success}</div>
                  </div>
                </div>
              }
            />
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Long-Term Metrics" subtitle="Track health over months, not just days.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-5">
          {["MTTR", "incident_frequency", "advisory_accuracy", "trust_score", "stability_index"].map((metric) => (
            <div key={metric} className="rounded-xl border p-4">
              <div className="text-sm text-gray-500">Metric</div>
              <div className="mt-1 font-medium">{metric}</div>
            </div>
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Continuous Evolution Loop" subtitle="Use feedback to tune, validate, and release gradually.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-5">
          {["real usage", "feedback", "rule tuning", "ML training", "validation"].map((step, index) => (
            <div key={step} className="rounded-xl border p-4">
              <div className="text-sm text-gray-500">Step {index + 1}</div>
              <div className="mt-1 font-medium">{step}</div>
            </div>
          ))}
        </div>
      </ControlSection>

      <div className="flex flex-wrap gap-2">
        <Link to="/post-go-live" className="rounded-xl border bg-black px-4 py-2 text-sm font-medium text-white">
          Back to 30-day plan
        </Link>
        <Link to="/go-live" className="rounded-xl border px-4 py-2 text-sm font-medium">
          Review go-live gate
        </Link>
      </div>
    </ControlPageFrame>
  );
}
