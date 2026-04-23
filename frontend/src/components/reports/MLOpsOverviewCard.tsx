import type { MLOpsBacktest, MLOpsOverview } from "../../types/report";

type Props = {
  data: MLOpsOverview | null;
  backtest?: MLOpsBacktest | null;
  onLoad: () => void;
  onTrain: () => void;
  onBacktest: (modelId: string) => void;
  onPromote: (modelId: string) => void;
  onRollback: () => void;
  onApprove: (approvalId: string) => void;
  onReject: (approvalId: string) => void;
};

export default function MLOpsOverviewCard({
  data,
  backtest,
  onLoad,
  onTrain,
  onBacktest,
  onPromote,
  onRollback,
  onApprove,
  onReject,
}: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold">MLOps Control Plane</h2>
        <div className="flex flex-wrap gap-2">
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onLoad}>
            Load Overview
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onTrain}>
            Train Model
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onRollback}>
            Rollback
          </button>
        </div>
      </div>

      {!data ? (
        <div className="mt-4 text-sm text-gray-500">No MLOps overview loaded.</div>
      ) : (
        <div className="mt-4 space-y-5">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Models</div>
              <div className="mt-2 space-y-2">
                {data.models.map((model) => (
                  <div key={model.id} className="rounded-lg border p-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div>
                        <div className="font-medium">{model.model_name}</div>
                        <div className="text-xs text-gray-500">
                          {model.version} · {model.status} · drift {model.drift_score}
                        </div>
                      </div>
                      <div className="flex flex-wrap gap-2">
                        <button
                          type="button"
                          className="rounded-lg border px-3 py-1 text-xs font-medium"
                          onClick={() => onBacktest(model.id)}
                        >
                          Backtest
                        </button>
                        <button
                          type="button"
                          className="rounded-lg border px-3 py-1 text-xs font-medium"
                          onClick={() => onPromote(model.id)}
                        >
                          Promote
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Experiments</div>
              <div className="mt-2 space-y-2">
                {data.experiments.map((item) => (
                  <div key={item.id} className="rounded-lg border p-3 text-sm">
                    <div className="font-medium">{item.model_name}</div>
                    <div className="mt-1 text-gray-600">
                      dataset {item.dataset_version} · feature {item.feature_version}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Pending Approvals</div>
              <div className="mt-2 space-y-2">
                {data.approvals.length === 0 ? (
                  <div className="text-sm text-gray-500">No pending approvals.</div>
                ) : (
                  data.approvals.map((approval) => (
                    <div key={String(approval.id)} className="rounded-lg border p-3 text-sm">
                      <div className="font-medium">{String(approval.model_name ?? approval.model_id ?? "model")}</div>
                      <div className="mt-1 text-gray-600">
                        status {String(approval.status ?? "pending")} · {String(approval.reason ?? "")}
                      </div>
                      <div className="mt-2 flex gap-2">
                        <button
                          type="button"
                          className="rounded-lg border px-3 py-1 text-xs font-medium"
                          onClick={() => onApprove(String(approval.id))}
                        >
                          Approve
                        </button>
                        <button
                          type="button"
                          className="rounded-lg border px-3 py-1 text-xs font-medium"
                          onClick={() => onReject(String(approval.id))}
                        >
                          Reject
                        </button>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>

            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Rollbacks</div>
              <div className="mt-2 space-y-2">
                {data.rollbacks.length === 0 ? (
                  <div className="text-sm text-gray-500">No rollback history.</div>
                ) : (
                  data.rollbacks.map((item) => (
                    <div key={String(item.id ?? JSON.stringify(item))} className="rounded-lg border p-3 text-sm">
                      <div className="font-medium">Rollback record</div>
                      <div className="mt-1 text-gray-600">
                        from {String(item.from_model_id ?? "n/a")} to {String(item.to_model_id ?? "n/a")}
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>

          {backtest && (
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Backtest Result</div>
              <div className="mt-2 grid grid-cols-2 gap-3 md:grid-cols-4">
                <div className="rounded-lg border p-3">
                  <div className="text-xs text-gray-500">MAE</div>
                  <div className="mt-1 text-lg font-semibold">{String(backtest.metrics.mae ?? "n/a")}</div>
                </div>
                <div className="rounded-lg border p-3">
                  <div className="text-xs text-gray-500">RMSE</div>
                  <div className="mt-1 text-lg font-semibold">{String(backtest.metrics.rmse ?? "n/a")}</div>
                </div>
                <div className="rounded-lg border p-3">
                  <div className="text-xs text-gray-500">Missed Spikes</div>
                  <div className="mt-1 text-lg font-semibold">{String(backtest.metrics.missed_spikes ?? "n/a")}</div>
                </div>
                <div className="rounded-lg border p-3">
                  <div className="text-xs text-gray-500">Recall</div>
                  <div className="mt-1 text-lg font-semibold">
                    {String(backtest.metrics.surge_detection_recall ?? "n/a")}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </section>
  );
}
