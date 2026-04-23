import type { MarlOverview, MarlRunResult } from "../../types/report";

type Props = {
  overview: MarlOverview | null;
  runResult: MarlRunResult | null;
  selectedSnapshotId: string | null;
  selectedCandidateKey: string | null;
  onSelectSnapshot: (id: string) => void;
  onSelectCandidate: (key: string) => void;
  onLoad: () => void;
  onRun: () => void;
  onApprove: () => void;
  onReject: () => void;
};

export default function MarlControlCard({
  overview,
  runResult,
  selectedSnapshotId,
  selectedCandidateKey,
  onSelectSnapshot,
  onSelectCandidate,
  onLoad,
  onRun,
  onApprove,
  onReject,
}: Props) {
  const selectedCandidate =
    runResult?.candidates.find((item) => `${item.action}:${item.target}` === selectedCandidateKey) ??
    runResult?.selected ??
    null;
  const scoreDelta =
    selectedCandidate && overview ? selectedCandidate.score - overview.policy.score : null;

  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold">MARL Control</h2>
        <div className="flex flex-wrap gap-2">
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onLoad}>
            Load Overview
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onRun}>
            Run Shadow Cycle
          </button>
        </div>
      </div>

      {!overview ? (
        <div className="mt-4 text-sm text-gray-500">No MARL overview loaded.</div>
      ) : (
        <div className="mt-4 space-y-4">
          <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Mode</div>
              <div className="mt-1 text-lg font-semibold">{overview.mode}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Exploration</div>
              <div className="mt-1 text-lg font-semibold">{overview.exploration_rate}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Nodes</div>
              <div className="mt-1 text-lg font-semibold">{runResult?.state.node_count ?? 0}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Edges</div>
              <div className="mt-1 text-lg font-semibold">{runResult?.state.edge_count ?? 0}</div>
            </div>
          </div>

          <div className="rounded-xl border p-3 text-sm text-gray-700">
            Policy {overview.policy.version} · {overview.policy.status} · score {overview.policy.score.toFixed(2)}
          </div>

          <div>
            <div className="mb-2 text-sm font-medium text-gray-600">Policy Compare</div>
            <div className="grid gap-3 md:grid-cols-2">
              <div className="rounded-xl border p-3">
                <div className="text-sm text-gray-500">Approved Policy</div>
                <div className="mt-1 font-medium">
                  {overview.policy.version} · {overview.policy.status}
                </div>
                <div className="mt-2 text-sm text-gray-600">
                  score {overview.policy.score.toFixed(2)}
                </div>
                <div className="mt-2 flex flex-wrap gap-2 text-xs text-gray-600">
                  {Object.entries(overview.policy.weights).map(([action, weight]) => (
                    <span key={action} className="rounded-full border px-2 py-1">
                      {action} {weight.toFixed(2)}
                    </span>
                  ))}
                </div>
              </div>

              <div className="rounded-xl border p-3">
                <div className="text-sm text-gray-500">Selected Candidate</div>
                {selectedCandidate ? (
                  <>
                    <div className="mt-1 font-medium">
                      {selectedCandidate.action} → {selectedCandidate.target}
                    </div>
                    <div className="mt-2 text-sm text-gray-600">
                      score {selectedCandidate.score.toFixed(2)} · reward {selectedCandidate.reward.toFixed(2)} · risk{" "}
                      {selectedCandidate.risk.risk_level}
                    </div>
                    <div className="mt-2 text-sm text-gray-600">
                      local gain {selectedCandidate.local_gain.toFixed(2)} · global gain{" "}
                      {selectedCandidate.global_gain.toFixed(2)}
                    </div>
                    <div className="mt-2 text-xs text-gray-500">
                      approval {selectedCandidate.requires_approval ? "required" : "not required"}
                    </div>
                  </>
                ) : (
                  <div className="mt-2 text-sm text-gray-500">No candidate selected yet.</div>
                )}
              </div>
            </div>
            <div className="mt-2 text-sm text-gray-600">
              {scoreDelta === null
                ? "Select a candidate to compare its score with the approved policy."
                : `Score delta vs approved policy: ${scoreDelta >= 0 ? "+" : ""}${scoreDelta.toFixed(2)}`}
            </div>
          </div>

          <div>
            <div className="mb-2 text-sm font-medium text-gray-600">Selected Action</div>
            <div className="rounded-xl border p-3 text-sm text-gray-700">
              {runResult?.selected ? (
                <>
                  <div className="font-medium">
                    {runResult.selected.action} → {runResult.selected.target}
                  </div>
                  <div className="mt-1 text-gray-600">
                    reward {runResult.selected.reward.toFixed(2)} · risk {runResult.selected.risk.risk_level} · approval{" "}
                    {runResult.selected.requires_approval ? "required" : "not required"}
                  </div>
                </>
              ) : (
                "No run result yet."
              )}
            </div>
          </div>

          <div>
            <div className="mb-2 text-sm font-medium text-gray-600">Top Candidates</div>
            <div className="space-y-2">
              {!runResult || runResult.candidates.length === 0 ? (
                <div className="rounded-xl border p-3 text-sm text-gray-500">No candidate actions.</div>
              ) : (
                runResult.candidates.slice(0, 4).map((item) => (
                  <button
                    key={`${item.action}:${item.target}`}
                    type="button"
                    onClick={() => onSelectCandidate(`${item.action}:${item.target}`)}
                    className={`w-full rounded-xl border p-3 text-left text-sm transition ${
                      selectedCandidateKey === `${item.action}:${item.target}` ? "border-gray-900 bg-gray-50" : "hover:bg-gray-50"
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="font-medium">
                        {item.action} → {item.target}
                      </div>
                      <div className="text-gray-500">
                        score {item.score.toFixed(2)} · {item.policy_decision}
                      </div>
                    </div>
                    <div className="mt-1 text-gray-600">
                      local gain {item.local_gain.toFixed(2)} · global gain {item.global_gain.toFixed(2)} · risk{" "}
                      {item.risk.risk_level}
                    </div>
                  </button>
                ))
              )}
            </div>
          </div>

          <div>
            <div className="mb-2 text-sm font-medium text-gray-600">Policy Snapshots</div>
            <div className="space-y-2">
              {overview.snapshots.length === 0 ? (
                <div className="rounded-xl border p-3 text-sm text-gray-500">No policy snapshots recorded.</div>
              ) : (
                overview.snapshots.slice(0, 5).map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => onSelectSnapshot(item.id)}
                    className={`w-full rounded-xl border p-3 text-left text-sm transition ${
                      selectedSnapshotId === item.id ? "border-gray-900 bg-gray-50" : "hover:bg-gray-50"
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="font-medium">{item.version}</div>
                      <div className="text-gray-500">{item.status}</div>
                    </div>
                    <div className="mt-1 text-gray-600">
                      score {item.score.toFixed(2)} · {item.created_at}
                    </div>
                  </button>
                ))
              )}
            </div>
          </div>

          <div className="flex flex-wrap gap-3">
            <button
              type="button"
              className="rounded-xl border px-4 py-2 text-sm font-medium disabled:opacity-50"
              onClick={onApprove}
              disabled={!selectedSnapshotId}
            >
              Approve Snapshot
            </button>
            <button
              type="button"
              className="rounded-xl border px-4 py-2 text-sm font-medium disabled:opacity-50"
              onClick={onReject}
              disabled={!selectedSnapshotId}
            >
              Reject Snapshot
            </button>
          </div>

          <div className="rounded-xl border p-3 text-sm text-gray-700">{overview.summary.join(" · ")}</div>
        </div>
      )}
    </section>
  );
}
