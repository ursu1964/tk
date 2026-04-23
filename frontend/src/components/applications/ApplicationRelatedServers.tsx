import { useNavigate } from "react-router-dom";
import type { RelatedServerItem } from "../../types/application";

type Props = {
  data: RelatedServerItem[];
};

export default function ApplicationRelatedServers({ data }: Props) {
  const navigate = useNavigate();
  const explanation =
    data.length === 0
      ? "No servers are linked, so this app may be abstracted away from the current ticket."
      : data.length === 1
        ? "One linked server means the application footprint is narrow and easier to isolate."
        : `${data.length} linked servers mean the application has a wider footprint and can influence more of the estate.`;

  return (
    <div className="analytics-surface surface-card p-4">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">Related servers</div>
          <h3 className="analytics-surface__title">Hosts tied to this application</h3>
        </div>
      </div>
      <div className="mb-3 rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">{explanation}</div>
      {data.length === 0 ? (
        <div className="text-sm text-gray-500">No related servers.</div>
      ) : (
        <div className="space-y-2">
          {data.map((item) => (
            <button
              key={item.id}
              onClick={() => navigate(`/servers/${item.id}`)}
              className="block w-full rounded-xl border border-[var(--border)] bg-white p-3 text-left transition hover:border-[var(--primary)] hover:bg-[var(--surface-soft)]"
            >
              <div className="font-medium">{item.hostname}</div>
              <div className="text-sm text-gray-600">
                IP: {item.ip_address ?? "N/A"} · Env: {item.environment ?? "N/A"}
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
