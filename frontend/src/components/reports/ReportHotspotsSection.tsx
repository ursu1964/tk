import type { HotspotServerItem } from "../../types/analytics";

type Props = {
  data: HotspotServerItem[];
};

export default function ReportHotspotsSection({ data }: Props) {
  return (
    <section className="report-section surface-card report-table-shell analytics-surface">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">Hotspot servers</div>
          <h3 className="analytics-surface__title">Where incident gravity is concentrating</h3>
          <p className="analytics-surface__subtitle">
            These hosts are the fastest way to understand which infrastructure is pulling the most weight.
          </p>
        </div>
      </div>
      <table className="report-table analytics-table">
        <thead>
          <tr className="text-left">
            <th className="pb-2 pr-4">Hostname</th>
            <th className="pb-2 pr-4">Incident Count</th>
            <th className="pb-2 pr-4">Weighted Score</th>
          </tr>
        </thead>
        <tbody>
          {data.map((item) => (
            <tr key={item.server_id}>
              <td className="py-2 pr-4">{item.hostname}</td>
              <td className="py-2 pr-4">{item.incident_count}</td>
              <td className="py-2 pr-4">{item.weighted_score}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
