import { ControlDecisionCard, ControlPageFrame, ControlSection } from "../components/control";
import { Link } from "react-router-dom";

const modules: Array<{
  title: string;
  why: string[];
  impact: string[];
  confidence: number;
  risk: string;
  consequence: string;
}> = [
  {
    title: "1. System Mental Model",
    why: ["Entropy = disorder", "Advisory = recommendation, not command", "Risk and confidence are separate"],
    impact: ["Builds a stable mental model", "Prevents over-trusting the model"],
    confidence: 95,
    risk: "Low",
    consequence: "Operators understand what the system is actually doing",
  },
  {
    title: "2. Reading the UI",
    why: ["Command Center is the situation view", "Advisory Panel is the decision view", "System Stability is the trend view"],
    impact: ["Faster classification", "Better orientation under pressure"],
    confidence: 92,
    risk: "Low",
    consequence: "Operators can classify state in seconds",
  },
  {
    title: "3. Decision Making",
    why: ["Never act on confidence alone", "Consider impact and risk", "Prefer simulate-first for medium/high risk"],
    impact: ["Better approvals", "Fewer bad interventions"],
    confidence: 90,
    risk: "Medium",
    consequence: "Operators make decisions with consequences in mind",
  },
  {
    title: "4. Simulation Usage",
    why: ["Simulation previews consequences", "Twin results can reverse intuition", "No approval without simulation for risky actions"],
    impact: ["Higher trust", "Lower override burden"],
    confidence: 94,
    risk: "Medium",
    consequence: "Operators validate before they act",
  },
  {
    title: "5. War-Room Behavior",
    why: ["Focus on the top advisory", "Ignore noise", "Follow the flow under stress"],
    impact: ["Lower cognitive load", "Faster time-to-decision"],
    confidence: 88,
    risk: "High",
    consequence: "Operators stay effective when the system is noisy",
  },
  {
    title: "6. Failure & Override",
    why: ["AI can be wrong", "Operators keep final authority", "Override is part of the loop"],
    impact: ["Safer operations", "Better feedback to the system"],
    confidence: 100,
    risk: "Low",
    consequence: "Humans remain the final decision layer",
  },
];

const drills = [
  "Classify stable vs unstable vs critical in under 5 seconds.",
  "Choose simulate-first when confidence is high but risk is also high.",
  "Reject noisy advisories and keep only the top 2 actions visible.",
  "Use the twin to validate a root-cause recommendation before approval.",
];

const metrics = [
  { label: "Time to decision", value: "< 10s", hint: "How quickly the operator classifies the situation" },
  { label: "Simulation usage", value: "Mandatory", hint: "Required for medium/high risk actions" },
  { label: "Decision accuracy", value: "Measured", hint: "Compare human outcome vs system recommendation" },
  { label: "Override frequency", value: "Tracked", hint: "Indicates trust calibration or model drift" },
];

export default function OperatorTrainingPage() {
  return (
    <ControlPageFrame
      title="Operator Training Playbook"
      subtitle="Train operators to think with the system under pressure."
      stateLabel="Training"
      stateTone="watch"
      kpis={metrics}
    >
      <ControlSection title="Training Objective" subtitle="Operators must answer four questions in seconds.">
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
          {[
            "What is happening?",
            "What is affected?",
            "What should I do?",
            "What happens if I do it?",
          ].map((question) => (
            <div key={question} className="rounded-xl border p-4">
              <div className="text-sm text-gray-500">Critical question</div>
              <div className="mt-1 text-lg font-semibold">{question}</div>
            </div>
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Training Modules" subtitle="Teach the operator workflow in the same order they will use it.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          {modules.map((module) => (
            <ControlDecisionCard key={module.title} {...module} />
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Scenario Drills" subtitle="Use these to practice under time pressure.">
        <div className="grid grid-cols-1 gap-3">
          {drills.map((drill, index) => (
            <div key={drill} className="rounded-xl border p-4">
              <div className="text-sm text-gray-500">Drill {index + 1}</div>
              <div className="mt-1 text-base font-medium">{drill}</div>
            </div>
          ))}
        </div>
      </ControlSection>

      <div className="flex justify-end">
        <Link to="/certification" className="rounded-xl border bg-black px-4 py-2 text-sm font-medium text-white">
          Open certification pack
        </Link>
      </div>
    </ControlPageFrame>
  );
}
