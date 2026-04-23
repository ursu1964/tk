import { ControlDecisionCard, ControlPageFrame, ControlSection } from "../components/control";
import { Link } from "react-router-dom";

type WeekPlan = {
  week: string;
  title: string;
  goal: string;
  rules: string[];
  monitor: string[];
  outcome: string;
};

const weeks: WeekPlan[] = [
  {
    week: "Week 1",
    title: "Observation",
    goal: "Prove the system behaves correctly under real conditions without pressure.",
    rules: ["Advisory only", "Operators may ignore recommendations", "No urgency to adopt"],
    monitor: ["Entropy trends", "Advisory generation rate", "System errors", "UI usage patterns"],
    outcome: "No obvious nonsense. Fix incorrect or missing advisories immediately.",
  },
  {
    week: "Week 2",
    title: "Guided Usage",
    goal: "Introduce the system into live decisions lightly.",
    rules: ["Use the system for a few decisions per day", "Simulation required for risky actions", "Keep human approval"],
    monitor: ["Simulation usage rate", "Decision latency", "Operator comments", "Override rate"],
    outcome: "Operators start to use the system as a second opinion.",
  },
  {
    week: "Week 3",
    title: "Measured Adoption",
    goal: "Measure whether the system is actually helping in production.",
    rules: ["Use on more cases", "Compare AI suggestions to actual outcomes", "Track ignored vs accepted advisories"],
    monitor: ["Advisory acceptance rate", "Correct / incorrect / ignored", "Resolution time", "Escalation rate"],
    outcome: "The team can see where the system is valuable and where it is not.",
  },
  {
    week: "Week 4",
    title: "Optimization + Decision Gate",
    goal: "Decide whether to expand, tune, or hold the current posture.",
    rules: ["Review the evidence", "Tune only what is clearly wrong", "Do not expand autonomy without proof"],
    monitor: ["Trust trend", "Operator confidence", "Incident recovery time", "Model drift"],
    outcome: "A go / no-go decision for the next phase of adoption.",
  },
];

const metrics = [
  { label: "Objective", value: "Trusted + used daily" },
  { label: "Weeks", value: "4" },
  { label: "Primary signal", value: "Operator behavior" },
  { label: "Decision gate", value: "Adoption evidence" },
];

export default function PostGoLivePlanPage() {
  return (
    <ControlPageFrame
      title="Post-Go-Live Plan"
      subtitle="The first 30 days are about behavior, trust, and feedback loops."
      stateLabel="Adoption"
      stateTone="watch"
      kpis={metrics}
    >
      <ControlSection title="Objective" subtitle="Make the system trusted, used daily, and measurably valuable.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <div className="rounded-xl border p-4">
            <div className="text-sm text-gray-500">Desired state</div>
            <div className="mt-1 text-lg font-semibold">Trusted</div>
          </div>
          <div className="rounded-xl border p-4">
            <div className="text-sm text-gray-500">Desired state</div>
            <div className="mt-1 text-lg font-semibold">Used daily</div>
          </div>
          <div className="rounded-xl border p-4">
            <div className="text-sm text-gray-500">Desired state</div>
            <div className="mt-1 text-lg font-semibold">Measurably valuable</div>
          </div>
        </div>
      </ControlSection>

      <ControlSection title="Four-Week Plan" subtitle="A controlled adoption and optimization loop.">
        <div className="space-y-4">
          {weeks.map((week) => (
            <ControlDecisionCard
              key={week.week}
              title={`${week.week} - ${week.title}`}
              why={[week.goal]}
              impact={week.monitor.map((item) => `Monitor: ${item}`)}
              confidence={week.week === "Week 4" ? 90 : 85}
              risk="Low"
              consequence={week.outcome}
            />
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Success Metrics" subtitle="Track behavior, not just system uptime.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          {[
            "time_to_decision",
            "decision_accuracy",
            "simulation_usage_rate",
            "advisory_acceptance_rate",
          ].map((metric) => (
            <div key={metric} className="rounded-xl border p-4">
              <div className="text-sm text-gray-500">Metric</div>
              <div className="mt-1 font-medium">{metric}</div>
            </div>
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Operational Rules" subtitle="Keep the system useful without forcing adoption.">
        <ul className="space-y-2 text-sm text-gray-700">
          <li>- Week 1: advisory only, no pressure to use the system.</li>
          <li>- Week 2: guided usage for a limited number of decisions.</li>
          <li>- Week 3: measure whether the system is improving outcomes.</li>
          <li>- Week 4: decide whether to optimize, expand, or hold.</li>
        </ul>
      </ControlSection>

      <div className="flex flex-wrap gap-2">
        <Link to="/go-live" className="rounded-xl border bg-black px-4 py-2 text-sm font-medium text-white">
          Back to go-live gate
        </Link>
        <Link to="/training" className="rounded-xl border px-4 py-2 text-sm font-medium">
          Review training
        </Link>
      </div>
    </ControlPageFrame>
  );
}
