import type { IncidentPressureItem } from "../../types/analytics";

type Props = {
  data: IncidentPressureItem[];
};

export default function IncidentPressureChart({ data }: Props) {
  return (
    <div className="rounded-2xl border p-4">
      <h3 className="mb-4 text-lg font-semibold">Incident Pressure</h3>
      <div className="space-y-3">
        {data.map((item) => (
          <div key={`p-${item.priority ?? "none"}`}>
            <div className="mb-1 flex justify-between text-sm">
              <span>Priority {item.priority ?? "N/A"}</span>
              <span>{item.weighted_pressure}</span>
            </div>
            <div className="h-3 rounded bg-gray-200">
              <div
                className="h-3 rounded bg-black"
                style={{ width: `${Math.min(item.weighted_pressure * 10, 100)}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
