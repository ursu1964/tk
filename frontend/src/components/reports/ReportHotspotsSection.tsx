import type { HotspotServerItem } from "../../types/analytics";

type Props = {
  data: HotspotServerItem[];
};

export default function ReportHotspotsSection({ data }: Props) {
  return (
    <section className="report-section surface-card report-table-shell">
      <h2 className="section-header__title">Hotspot Servers</h2>
      <table className="report-table">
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
