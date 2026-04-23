import { useNavigate } from "react-router-dom";
import type { HotspotServerItem } from "../../types/analytics";

type Props = {
  data: HotspotServerItem[];
};

export default function HotspotServersChart({ data }: Props) {
  const navigate = useNavigate();

  return (
    <div className="rounded-2xl border bg-white p-4">
      <h3 className="mb-4 text-lg font-semibold">Hotspot Servers</h3>
      <div className="space-y-3">
        {data.map((item) => (
          <button
            key={item.server_id}
            onClick={() => navigate(`/servers/${item.server_id}`)}
            className="block w-full rounded-xl p-2 text-left hover:bg-gray-50"
          >
            <div className="mb-1 flex justify-between text-sm">
              <span>{item.hostname}</span>
              <span>{item.weighted_score}</span>
            </div>
            <div className="h-3 rounded bg-gray-200">
              <div
                className="h-3 rounded bg-black"
                style={{ width: `${Math.min(item.weighted_score * 10, 100)}%` }}
              />
            </div>
          </button>
        ))}
      </div>
    </div>
  );
}
