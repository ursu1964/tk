import { useNavigate } from "react-router-dom";
import type { RelatedIncidentItem } from "../../types/server";

type Props = {
  data: RelatedIncidentItem[];
};

export default function ServerRelatedIncidents({ data }: Props) {
  const navigate = useNavigate();

  return (
    <div className="analytics-surface surface-card p-4">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">Related incidents</div>
          <h3 className="analytics-surface__title">Where this server appears in the incident path</h3>
        </div>
      </div>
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
                <td className="py-2 pr-4">{item.priority ?? "N/A"}</td>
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
