import type { IncidentTrendItem } from "../../types/analytics";

type Props = {
  data: IncidentTrendItem[];
};

export default function IncidentsOverTimeChart({ data }: Props) {
  const max = Math.max(...data.map((d) => d.incident_count), 1);

  return (
    <div className="rounded-2xl border p-4">
      <h3 className="mb-4 text-lg font-semibold">Incidents Over Time</h3>
      <div className="flex h-56 items-end gap-2">
        {data.map((item) => (
          <div key={item.bucket_start} className="flex flex-1 flex-col items-center">
            <div
              className="w-full rounded-t bg-black"
              style={{
                height: `${(item.incident_count / max) * 180}px`,
              }}
            />
            <div className="mt-2 text-center text-xs">
              {new Date(item.bucket_start).toLocaleDateString()}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
