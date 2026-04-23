import { useNavigate } from "react-router-dom";
import type { ApplicationRead } from "../../types/application";

type Props = {
  data: ApplicationRead[];
};

export default function ApplicationTable({ data }: Props) {
  const navigate = useNavigate();

  return (
    <div className="rounded-2xl border bg-white p-4">
      <h2 className="mb-4 text-xl font-semibold">Applications</h2>
      <table className="min-w-full text-sm">
        <thead>
          <tr className="text-left">
            <th className="pb-2 pr-4">Name</th>
            <th className="pb-2 pr-4">Tier</th>
            <th className="pb-2 pr-4">Owner</th>
            <th className="pb-2 pr-4">Action</th>
          </tr>
        </thead>
        <tbody>
          {data.map((item) => (
            <tr key={item.id} className="border-t">
              <td className="py-2 pr-4">{item.name}</td>
              <td className="py-2 pr-4">{item.tier ?? "N/A"}</td>
              <td className="py-2 pr-4">{item.owner ?? "N/A"}</td>
              <td className="py-2 pr-4">
                <button
                  onClick={() => navigate(`/applications/${item.id}`)}
                  className="rounded-lg border px-3 py-1 text-sm"
                >
                  Open
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
