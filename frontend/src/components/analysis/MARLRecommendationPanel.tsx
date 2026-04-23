import type {
  MarlPolicyVersion,
  MarlRecommendation,
  MarlShadowComparison,
  MarlTrainingRun,
} from "../../features/marl/types";

type Props = {
  isVisible: boolean;
  isPending?: boolean;
  trainingRun?: MarlTrainingRun | null;
  policyVersion?: MarlPolicyVersion | null;
  shadowComparison?: MarlShadowComparison | null;
  recommendations?: MarlRecommendation[];
};

export default function MARLRecommendationPanel({
  isVisible,
  isPending = false,
  trainingRun,
  policyVersion,
  shadowComparison,
  recommendations = [],
}: Props) {
  if (!isVisible) return null;

  return (
    <section className="rounded-2xl border bg-white p-4 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold">MARL Recommendations</h2>
        {isPending ? <div className="text-sm text-gray-500">Preparing comparison…</div> : null}
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-2">
        <div className="space-y-3">
          <div className="rounded-xl border p-3 text-sm">
            <div className="font-medium text-gray-600">Training Run</div>
            <div className="mt-1 text-gray-700">
              {trainingRun ? `${trainingRun.marl_run_id} · ${trainingRun.status}` : "No training run available."}
            </div>
          </div>

          <div className="rounded-xl border p-3 text-sm">
            <div className="font-medium text-gray-600">Policy Version</div>
            <div className="mt-1 text-gray-700">
              {policyVersion
                ? `${policyVersion.policy_name} ${policyVersion.version} · ${policyVersion.status}`
                : "No policy version available."}
            </div>
          </div>

          <div className="space-y-2">
            {recommendations.length === 0 ? (
              <div className="rounded-xl border p-3 text-sm text-gray-500">No MARL recommendations available.</div>
            ) : (
              recommendations.slice(0, 6).map((item) => (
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
                </div>
              ))
            )}
          </div>
        </div>

        <div className="rounded-xl border p-3 text-sm">
          <div className="font-medium text-gray-600">Shadow Comparison</div>
          {shadowComparison ? (
            <div className="mt-2 space-y-2">
              <div>Analysis: {shadowComparison.analysis_id}</div>
              <div>Scenario: {shadowComparison.scenario_id}</div>
              <div>Baseline actions: {shadowComparison.comparison.baseline_count}</div>
              <div>MARL actions: {shadowComparison.comparison.marl_count}</div>
            </div>
          ) : (
            <div className="mt-2 text-gray-500">Run shadow evaluation to compare baseline vs MARL.</div>
          )}
        </div>
      </div>
    </section>
  );
}

