import { useNavigate } from "react-router-dom";
import type { ServerRead } from "../../types/server";

type Props = {
  data: ServerRead[];
};

export default function ServerTable({ data }: Props) {
  const navigate = useNavigate();

  return (
    <div className="rounded-2xl border bg-white p-4">
      <h2 className="mb-4 text-xl font-semibold">Servers</h2>
      <table className="min-w-full text-sm">
        <thead>
          <tr className="text-left">
            <th className="pb-2 pr-4">Hostname</th>
            <th className="pb-2 pr-4">IP</th>
            <th className="pb-2 pr-4">Environment</th>
            <th className="pb-2 pr-4">Action</th>
          </tr>
        </thead>
        <tbody>
          {data.map((item) => (
            <tr key={item.id} className="border-t">
              <td className="py-2 pr-4">{item.hostname}</td>
              <td className="py-2 pr-4">{item.ip_address ?? "N/A"}</td>
              <td className="py-2 pr-4">{item.environment ?? "N/A"}</td>
              <td className="py-2 pr-4">
                <button
                  onClick={() => navigate(`/servers/${item.id}`)}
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
