import type { MarlRecommendation, MarlShadowComparison } from "../../types/report";

type Props = {
  items: MarlRecommendation[];
  shadowComparison: MarlShadowComparison | null;
  onTrain: () => void;
  onRunShadow: () => void;
  onPromote?: (policyVersionId: string) => void;
};

export default function MarlRecommendationPanel({
  items,
  shadowComparison,
  onTrain,
  onRunShadow,
  onPromote,
}: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold">MARL Recommendations</h2>
        <div className="flex flex-wrap gap-2">
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onTrain}>
            Train Policy
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onRunShadow}>
            Run Shadow
          </button>
        </div>
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-2">
        <div className="space-y-2">
          {items.length === 0 ? (
            <div className="text-sm text-gray-500">No MARL recommendations yet.</div>
          ) : (
            items.slice(0, 6).map((item) => (
              <div key={item.id} className="rounded-xl border p-3 text-sm">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="font-medium">
                    {item.proposed_action} → {item.target_node_id}
                  </div>
                  <div className="text-gray-500">{item.risk_level}</div>
                </div>
                <div className="mt-1 text-gray-600">
                  score {Number(item.score ?? 0).toFixed(2)} · status {item.status}
                </div>
                <div className="mt-1 text-gray-700">
                  {JSON.stringify(item.rationale)}
                </div>
                {onPromote ? (
                  <button
                    type="button"
                    className="mt-3 rounded-xl border px-3 py-2 text-xs font-medium"
                    onClick={() => onPromote(item.policy_version_id)}
                  >
                    Promote Policy
                  </button>
                ) : null}
              </div>
            ))
          )}
        </div>

        <div className="rounded-xl border p-3 text-sm">
          <div className="font-medium text-gray-600">Shadow Comparison</div>
          {shadowComparison ? (
            <div className="mt-2 space-y-2">
              <div>Baseline: {shadowComparison.baseline_action}</div>
              <div>MARL: {shadowComparison.marl_action}</div>
              <div className="text-gray-600">{JSON.stringify(shadowComparison.comparison)}</div>
            </div>
          ) : (
            <div className="mt-2 text-gray-500">Run a shadow evaluation to compare baseline vs MARL.</div>
          )}
        </div>
      </div>
    </section>
  );
}
