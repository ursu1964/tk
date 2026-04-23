import { useMemo, useState } from "react";

type ScenarioBuilderProps = {
  initialScenario: string;
  onRun: (scenario: string) => Promise<void>;
  running?: boolean;
};

export default function ScenarioBuilder({ initialScenario, onRun, running = false }: ScenarioBuilderProps) {
  const [scenario, setScenario] = useState(initialScenario);

  const preview = useMemo(() => {
    const value = scenario.trim();
    if (!value) {
      return "Describe the operator scenario you want to simulate.";
    }
    if (value.length > 120) {
      return `${value.slice(0, 120)}...`;
    }
    return value;
  }, [scenario]);

  const classification = useMemo(() => {
    const value = scenario.toLowerCase();
    if (!value.trim()) {
      return { label: "Unclassified", tone: "neutral", reason: "Enter a scenario to classify it." };
    }
    if (value.includes("restart") || value.includes("failover") || value.includes("rollback")) {
      return { label: "Recovery-first", tone: "warning", reason: "The scenario emphasizes remediation or failover." };
    }
    if (value.includes("scale") || value.includes("capacity") || value.includes("cpu")) {
      return { label: "Capacity-driven", tone: "info", reason: "The scenario is likely capacity or load related." };
    }
    if (value.includes("storm") || value.includes("noise") || value.includes("false positive")) {
      return { label: "Signal-noise", tone: "warning", reason: "The scenario appears to be about alert noise or filtering." };
    }
    return { label: "Topology-aware", tone: "info", reason: "The scenario will be interpreted through the current graph context." };
  }, [scenario]);

  return (
    <div className="rounded-2xl border bg-white p-4 shadow-sm">
      <div className="mb-3">
        <h3 className="text-lg font-semibold">Scenario Builder</h3>
        <p className="text-sm text-gray-500">Create a natural-language scenario before simulation.</p>
      </div>
      <textarea
        value={scenario}
        onChange={(event) => setScenario(event.target.value)}
        rows={5}
        className="w-full rounded-xl border p-3 text-sm outline-none transition focus:border-black"
        placeholder="Restart database first, then scale API if CPU remains above 90%"
      />
      <div className="mt-3 rounded-xl bg-slate-50 px-3 py-2 text-sm text-slate-600">
        <div className="font-medium text-slate-800">Preview</div>
        <div>{preview}</div>
      </div>
      <div className="mt-3 rounded-xl border border-slate-200 bg-white px-3 py-2">
        <div className="text-[11px] uppercase tracking-wide text-slate-400">Scenario classification</div>
        <div className="mt-1 flex items-center gap-2">
          <span
            className={`rounded-full px-2 py-1 text-xs font-medium ${
              classification.tone === "warning"
                ? "bg-amber-100 text-amber-800"
                : classification.tone === "info"
                  ? "bg-blue-100 text-blue-800"
                  : "bg-slate-100 text-slate-700"
            }`}
          >
            {classification.label}
          </span>
          <span className="text-sm text-slate-600">{classification.reason}</span>
        </div>
      </div>
      <button
        type="button"
        disabled={running}
        onClick={() => void onRun(scenario)}
        className="mt-4 inline-flex items-center rounded-xl bg-black px-4 py-2 text-sm font-medium text-white disabled:cursor-not-allowed disabled:opacity-60"
      >
        {running ? "Running..." : "Run Simulation"}
      </button>
    </div>
  );
}
