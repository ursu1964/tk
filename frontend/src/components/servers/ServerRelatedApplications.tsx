import { useNavigate } from "react-router-dom";
import type { RelatedApplicationItem } from "../../types/server";

type Props = {
  data: RelatedApplicationItem[];
};

export default function ServerRelatedApplications({ data }: Props) {
  const navigate = useNavigate();

  return (
    <div className="rounded-2xl border bg-white p-4">
      <h3 className="mb-4 text-lg font-semibold">Related Applications</h3>
      {data.length === 0 ? (
        <div className="text-sm text-gray-500">No related applications.</div>
      ) : (
        <div className="space-y-2">
          {data.map((item) => (
            <button
              key={item.id}
              onClick={() => navigate(`/applications/${item.id}`)}
              className="block w-full rounded-xl border p-3 text-left hover:bg-gray-50"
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
