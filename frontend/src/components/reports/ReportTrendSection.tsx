import type { IncidentTrendItem } from "../../types/analytics";

type Props = {
  data: IncidentTrendItem[];
};

export default function ReportTrendSection({ data }: Props) {
  return (
    <section className="report-section rounded-2xl border p-4">
      <h2 className="mb-4 text-xl font-semibold">Incidents Over Time</h2>
      <table className="min-w-full text-sm">
        <thead>
          <tr className="text-left">
            <th className="pb-2 pr-4">Bucket Start</th>
            <th className="pb-2 pr-4">Incident Count</th>
          </tr>
        </thead>
        <tbody>
          {data.map((item) => (
            <tr key={item.bucket_start} className="border-t">
              <td className="py-2 pr-4">{new Date(item.bucket_start).toLocaleString()}</td>
              <td className="py-2 pr-4">{item.incident_count}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
