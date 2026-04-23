import { useNavigate } from "react-router-dom";
import type { RelatedIncidentItem } from "../../types/server";

type Props = {
  data: RelatedIncidentItem[];
};

export default function ServerRelatedIncidents({ data }: Props) {
  const navigate = useNavigate();

  return (
    <div className="rounded-2xl border bg-white p-4">
      <h3 className="mb-4 text-lg font-semibold">Related Incidents</h3>
      {data.length === 0 ? (
        <div className="text-sm text-gray-500">No related incidents.</div>
      ) : (
        <table className="min-w-full text-sm">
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
