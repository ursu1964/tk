type RootCauseStep = {
  ticket_number: string;
  root_score: number;
  impact_reduction_score: number;
};

type Props = {
  isVisible: boolean;
  steps: RootCauseStep[];
};

export default function MarlRootCauseOrderCard({ isVisible, steps }: Props) {
  if (!isVisible) return null;

  return (
    <section className="rounded-2xl border bg-white p-4 shadow-sm">
      <h2 className="text-lg font-semibold">Recommended Root-First Solve Order</h2>
      <div className="mt-4 space-y-3">
        {steps.length === 0 ? (
          <div className="text-sm text-gray-500">No root-first ordering available.</div>
        ) : (
          steps.map((step, index) => (
            <div key={step.ticket_number} className="rounded-xl border p-3 text-sm">
              <div className="font-medium">
                {index + 1}. {step.ticket_number}
              </div>
              <div className="mt-1 text-gray-600">
                Root score {step.root_score.toFixed(2)} · Impact reduction {step.impact_reduction_score.toFixed(2)}
              </div>
            </div>
          ))
        )}
      </div>
    </section>
  );
}

