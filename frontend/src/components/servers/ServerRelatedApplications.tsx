import { useNavigate } from "react-router-dom";
import type { RelatedApplicationItem } from "../../types/server";

type Props = {
  data: RelatedApplicationItem[];
};

export default function ServerRelatedApplications({ data }: Props) {
  const navigate = useNavigate();

  return (
    <div className="analytics-surface surface-card p-4">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">Related applications</div>
          <h3 className="analytics-surface__title">Services tied to this host</h3>
        </div>
      </div>
      {data.length === 0 ? (
        <div className="text-sm text-gray-500">No related applications.</div>
      ) : (
        <div className="space-y-2">
          {data.map((item) => (
            <button
              key={item.id}
              onClick={() => navigate(`/applications/${item.id}`)}
              className="block w-full rounded-xl border border-[var(--border)] bg-white p-3 text-left transition hover:border-[var(--primary)] hover:bg-[var(--surface-soft)]"
            >
              <div className="font-medium">{item.name}</div>
              <div className="text-sm text-gray-600">
                Tier: {item.tier ?? "N/A"} · Owner: {item.owner ?? "N/A"}
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
