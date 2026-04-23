import type { EvolutionKillSwitch, EvolutionOverview } from "../../types/report";

type Props = {
  data: EvolutionOverview | null;
  killSwitch: EvolutionKillSwitch | null;
  selectedSuggestionId: string | null;
  onSelectSuggestion: (id: string) => void;
  onLoad: () => void;
  onEvaluate: () => void;
  onKillSwitch: () => void;
  onApprove: () => void;
  onReject: () => void;
};

export default function EvolutionControlCard({
  data,
  killSwitch,
  selectedSuggestionId,
  onSelectSuggestion,
  onLoad,
  onEvaluate,
  onKillSwitch,
  onApprove,
  onReject,
}: Props) {
  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold">Self-Evolution Control</h2>
        <div className="flex flex-wrap gap-2">
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onLoad}>
            Load Overview
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onEvaluate}>
            Evaluate Strategies
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onKillSwitch}>
            Run Kill Switch
          </button>
        </div>
      </div>

      {killSwitch && (
        <div className="mt-4 rounded-xl border p-3 text-sm text-gray-700">
          Autonomy enabled: {killSwitch.autonomy_enabled ? "Yes" : "No"} · {killSwitch.reason}
        </div>
      )}

      {!data ? (
        <div className="mt-4 text-sm text-gray-500">No evolution overview loaded.</div>
      ) : (
        <div className="mt-4 space-y-4">
          <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">States</div>
              <div className="mt-1 text-lg font-semibold">{data.states.length}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Strategies</div>
              <div className="mt-1 text-lg font-semibold">{data.strategies.length}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Suggestions</div>
              <div className="mt-1 text-lg font-semibold">{data.suggestions.length}</div>
            </div>
            <div className="rounded-xl border p-3">
              <div className="text-sm text-gray-500">Guardrails</div>
              <div className="mt-1 text-lg font-semibold">{data.guardrails.length}</div>
            </div>
          </div>

          <div>
            <div className="mb-2 text-sm font-medium text-gray-600">Active State</div>
            <div className="rounded-xl border p-3 text-sm text-gray-700">
              {data.states.length === 0
                ? "No state recorded."
                : `${data.states[0].name} · ${data.states[0].version} · ${data.states[0].enabled ? "enabled" : "disabled"}`}
            </div>
          </div>

          <div>
            <div className="mb-2 text-sm font-medium text-gray-600">Policy Suggestions</div>
            <div className="space-y-2">
              {data.suggestions.length === 0 ? (
                <div className="rounded-xl border p-3 text-sm text-gray-500">No suggestions recorded.</div>
              ) : (
                data.suggestions.map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => onSelectSuggestion(item.id)}
                    className={`w-full rounded-xl border p-3 text-left transition ${
                      selectedSuggestionId === item.id ? "border-gray-900 bg-gray-50" : "hover:bg-gray-50"
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="font-medium">{item.suggestion_code}</div>
                      <div className="text-sm text-gray-500">
                        {item.risk} risk · {item.status}
                      </div>
                    </div>
                    <div className="mt-1 text-sm text-gray-700">{item.suggestion}</div>
                    <div className="mt-1 text-xs text-gray-500">{item.created_at}</div>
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
              disabled={!selectedSuggestionId}
            >
              Approve
            </button>
            <button
              type="button"
              className="rounded-xl border px-4 py-2 text-sm font-medium disabled:opacity-50"
              onClick={onReject}
              disabled={!selectedSuggestionId}
            >
              Reject
            </button>
          </div>

          <div>
            <div className="mb-2 text-sm font-medium text-gray-600">Evolution Log</div>
            <div className="space-y-2">
              {data.logs.length === 0 ? (
                <div className="rounded-xl border p-3 text-sm text-gray-500">No evolution log entries yet.</div>
              ) : (
                data.logs.map((item) => (
                  <div key={item.id} className="rounded-xl border p-3 text-sm text-gray-700">
                    {item.version_from} → {item.version_to} · {item.component}
                  </div>
                ))
              )}
            </div>
          </div>

          <div>
            <div className="mb-2 text-sm font-medium text-gray-600">Recorded Outcomes</div>
            <div className="space-y-2">
              {data.outcomes.length === 0 ? (
                <div className="rounded-xl border p-3 text-sm text-gray-500">No action outcomes recorded.</div>
              ) : (
                data.outcomes.map((item) => (
                  <div key={item.id} className="rounded-xl border p-3 text-sm text-gray-700">
                    <div className="font-medium">{item.action}</div>
                    <div className="mt-1 text-gray-500">{item.created_at}</div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
