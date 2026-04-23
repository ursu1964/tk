import { ControlPageFrame, ControlSection } from "../components/control";
import { Link } from "react-router-dom";

type GateItem = {
  category: string;
  checks: string[];
};

const gateItems: GateItem[] = [
  {
    category: "System Readiness",
    checks: [
      "Core pipeline works end-to-end",
      "Event integrity enforced",
      "Job retries and dead-letter visibility work",
      "Outputs are deterministic for the same input",
    ],
  },
  {
    category: "Performance Readiness",
    checks: [
      "API latency stays under target",
      "Job processing stays within SLA",
      "UI refresh is under 2 seconds",
      "Load test covers 10x expected traffic",
    ],
  },
  {
    category: "Safety Readiness",
    checks: [
      "Shadow mode enforced",
      "No autonomous execution enabled",
      "Kill switch tested under load",
      "Policy guardrails block dangerous actions",
    ],
  },
  {
    category: "Intelligence Validation",
    checks: [
      "Advisory quality is acceptable in shadow mode",
      "Simulation is directionally reliable",
      "Incorrect advisories have been fixed",
    ],
  },
  {
    category: "Digital Twin Validation",
    checks: [
      "At least 100 scenarios tested",
      "Cascade failure handled",
      "Degradation scenarios validated",
      "Edge cases explored",
    ],
  },
  {
    category: "UI Readiness",
    checks: [
      "Operators can answer what is happening in under 10 seconds",
      "Every advisory shows why, impact, and risk",
      "Simulation is accessible from the decision view",
    ],
  },
  {
    category: "Operator Readiness",
    checks: [
      "Operators trained",
      "Operators certified",
      "Override procedures understood",
    ],
  },
  {
    category: "Observability Ready",
    checks: [
      "Five core metrics visible",
      "Dashboards usable",
      "Alerts configured",
    ],
  },
  {
    category: "Incident Response Ready",
    checks: [
      "Runbook tested",
      "P1 scenario simulated",
      "Recovery procedures validated",
    ],
  },
  {
    category: "Deployment Safety",
    checks: [
      "Staging to prod pipeline validated",
      "Rollback works",
      "Feature flags available",
    ],
  },
];

const execSummary = [
  {
    title: "What this system is",
    text: "A decision-support system that helps operators resolve incidents faster and more reliably.",
  },
  {
    title: "What problem it solves",
    text: "It reduces the time and error rate of manual log/metric/alert analysis under pressure.",
  },
  {
    title: "How it works",
    text: "Detect instability, analyze affected components, propose actions, simulate outcomes, and let humans approve.",
  },
  {
    title: "Safety guarantee",
    text: "The system does not execute actions autonomously. Humans review, simulate, and approve.",
  },
  {
    title: "Value delivered",
    text: "Faster incident resolution, less downtime, better decision consistency, lower cognitive load.",
  },
  {
    title: "How success is measured",
    text: "Resolution time decreases, escalation decreases, operator efficiency rises, and stability improves.",
  },
  {
    title: "Risks",
    text: "Recommendations can be imperfect, humans must stay in control, and the system needs continuous tuning.",
  },
  {
    title: "Deployment strategy",
    text: "Advisory-only shadow mode first, then assisted decision-making, with limited automation only in the future.",
  },
];

export default function GoLiveGatePage() {
  return (
    <ControlPageFrame
      title="Go-Live Gate"
      subtitle="Binary production readiness gate. All green or stop."
      stateLabel="Ready for review"
      stateTone="watch"
      kpis={[
        { label: "Gate rule", value: "ALL green = go live" },
        { label: "Failure rule", value: "ANY red = stop" },
        { label: "Safety mode", value: "Shadow first" },
        { label: "Operator role", value: "Human approval" },
      ]}
    >
      <ControlSection title="Readiness Gate" subtitle="If any item fails, do not go live.">
        <div className="space-y-4">
          {gateItems.map((group) => (
            <div key={group.category} className="rounded-xl border p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="text-lg font-semibold">{group.category}</div>
                <div className="text-sm text-gray-500">Binary: pass / fail</div>
              </div>
              <ul className="mt-3 space-y-2 text-sm text-gray-700">
                {group.checks.map((check) => (
                  <li key={check} className="flex items-start gap-2">
                    <span className="mt-1 inline-block h-2 w-2 rounded-full bg-emerald-500" />
                    <span>{check}</span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Executive Narrative" subtitle="Use this with leadership, without technical noise.">
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          {execSummary.map((item) => (
            <div key={item.title} className="rounded-xl border p-4">
              <div className="text-sm text-gray-500">{item.title}</div>
              <div className="mt-1 text-sm text-gray-700">{item.text}</div>
            </div>
          ))}
        </div>
      </ControlSection>

      <ControlSection title="Go / No-Go Rule" subtitle="Binary outcome only.">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <div className="rounded-xl border p-4">
            <div className="text-sm text-gray-500">Go live</div>
            <div className="mt-1 text-2xl font-semibold">All items green</div>
          </div>
          <div className="rounded-xl border p-4">
            <div className="text-sm text-gray-500">Stop</div>
            <div className="mt-1 text-2xl font-semibold">Any item red</div>
          </div>
        </div>
        <div className="mt-4 flex flex-wrap gap-2">
          <Link to="/training" className="rounded-xl border bg-black px-4 py-2 text-sm font-medium text-white">
            Review training
          </Link>
          <Link to="/certification" className="rounded-xl border px-4 py-2 text-sm font-medium">
            Review certification
          </Link>
        </div>
      </ControlSection>
    </ControlPageFrame>
  );
}
