type SimulationResult = {
  incidentReduction: string;
  slaImprovement: string;
  horizonSteps: number;
  note?: string;
};

type Props = {
  open: boolean;
  result: SimulationResult | null;
  onClose: () => void;
};

export default function SimulationModal({ open, result, onClose }: Props) {
  if (!open || !result) {
    return null;
  }

  return (
    <div className="sim-overlay fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
      <div className="w-full max-w-md space-y-4 rounded-2xl border border-border bg-panel p-6 text-slate-100 shadow-2xl">
        <h2 className="text-lg font-bold">Simulation Result</h2>
        <div className="rounded-xl border border-border bg-bg p-4 text-sm">
          <div>Incident reduction: {result.incidentReduction}</div>
          <div className="mt-2">SLA improvement: {result.slaImprovement}</div>
          <div className="mt-2 text-slate-400">System stabilizes in ~{result.horizonSteps} steps</div>
          {result.note ? <div className="mt-2 text-slate-400">{result.note}</div> : null}
        </div>
        <div className="flex justify-end">
          <button
            onClick={onClose}
            className="rounded-xl border border-slate-700 bg-white px-4 py-2 text-sm font-medium text-slate-900"
            type="button"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
