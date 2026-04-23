import { useNavigate } from "react-router-dom";
import type { RelatedIncidentItem } from "../../types/application";

type Props = {
  data: RelatedIncidentItem[];
};

export default function ApplicationRelatedIncidents({ data }: Props) {
  const navigate = useNavigate();
  const priorityBreakdown = data.reduce(
    (acc, item) => {
      if (item.priority === 1) acc.p1 += 1;
      else if (item.priority === 2) acc.p2 += 1;
      else acc.lower += 1;
      return acc;
    },
    { p1: 0, p2: 0, lower: 0 },
  );
  const explanation =
    data.length === 0
      ? "No incidents are linked, so this application is not currently showing up in the ticket path."
      : data.length === 1
        ? "One linked incident means this application is part of the current incident trail."
        : `${data.length} linked incidents suggest this application is a recurring pressure point or shared dependency.`;

  return (
    <div className="analytics-surface surface-card p-4">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">Related incidents</div>
          <h3 className="analytics-surface__title">Where this app appears in the ticket path</h3>
        </div>
      </div>
      <div className="mb-3 rounded-xl border bg-[var(--surface-soft)] p-3 text-sm text-[var(--text-muted)]">{explanation}</div>
      {data.length ? (
        <div className="mb-3 rounded-xl border bg-white p-3 text-xs text-[var(--text-muted)]">
          Priority breakdown: {priorityBreakdown.p1} P1 · {priorityBreakdown.p2} P2 · {priorityBreakdown.lower} lower priority
        </div>
      ) : null}
      {data.length === 0 ? (
        <div className="text-sm text-gray-500">No related incidents.</div>
      ) : (
        <table className="report-table analytics-table">
          <thead>
            <tr className="text-left">
              <th className="pb-2 pr-4">Number</th>
              <th className="pb-2 pr-4">Priority</th>
              <th className="pb-2 pr-4">State</th>
              <th className="pb-2 pr-4">Description</th>
              <th className="pb-2 pr-4">Action</th>
            </tr>
          </thead>
          <tbody>
            {data.map((item) => (
              <tr key={item.sys_id} className="border-t">
                <td className="py-2 pr-4">{item.number}</td>
                <td className="py-2 pr-4">{item.priority === 1 ? "P1" : item.priority === 2 ? "P2" : item.priority ? `P${item.priority}` : "N/A"}</td>
                <td className="py-2 pr-4">{item.state ?? "N/A"}</td>
                <td className="py-2 pr-4">{item.short_description ?? "N/A"}</td>
                <td className="py-2 pr-4">
                  <button
                    onClick={() => navigate(`/incidents/${item.sys_id}`)}
                    className="rounded-lg border px-3 py-1 text-sm"
                  >
                    Open
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
