import type { SimulationRunRequest } from "../../types/report";

type Props = {
  scenarioCode: string;
  steps: number;
  chaosIntensity: number;
  onScenarioChange: (value: string) => void;
  onStepsChange: (value: number) => void;
  onChaosChange: (value: number) => void;
  onRun: () => void;
  onPolicyTest: () => void;
};

export default function DigitalTwinControlCard({
  scenarioCode,
  steps,
  chaosIntensity,
  onScenarioChange,
  onStepsChange,
  onChaosChange,
  onRun,
  onPolicyTest,
}: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Simulation Controls</h2>

      <div className="grid gap-3 md:grid-cols-3">
        <label className="space-y-1 text-sm">
          <span className="text-gray-500">Scenario</span>
          <select
            className="w-full rounded-xl border px-3 py-2"
            value={scenarioCode}
            onChange={(event) => onScenarioChange(event.target.value)}
          >
            <option value="degradation">degradation</option>
            <option value="p1_outage">p1_outage</option>
            <option value="event_storm">event_storm</option>
            <option value="load_spike">load_spike</option>
            <option value="dependency_break">dependency_break</option>
          </select>
        </label>

        <label className="space-y-1 text-sm">
          <span className="text-gray-500">Steps</span>
          <input
            className="w-full rounded-xl border px-3 py-2"
            type="number"
            min={10}
            max={200}
            value={steps}
            onChange={(event) => onStepsChange(Number(event.target.value))}
          />
        </label>

        <label className="space-y-1 text-sm">
          <span className="text-gray-500">Chaos Intensity</span>
          <input
            className="w-full"
            type="range"
            min={0}
            max={1}
            step={0.05}
            value={chaosIntensity}
            onChange={(event) => onChaosChange(Number(event.target.value))}
          />
          <div className="text-xs text-gray-500">{chaosIntensity.toFixed(2)}</div>
        </label>
      </div>

      <div className="mt-4 flex flex-wrap gap-3">
        <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onRun}>
          Run Simulation
        </button>
        <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onPolicyTest}>
          Policy Test
        </button>
      </div>
    </section>
  );
}
