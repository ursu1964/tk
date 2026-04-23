import type { IncidentTrendItem } from "../../types/analytics";

type Props = {
  data: IncidentTrendItem[];
};

export default function ReportTrendSection({ data }: Props) {
  return (
    <section className="report-section surface-card report-table-shell analytics-surface">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">Trend view</div>
          <h3 className="analytics-surface__title">How incidents are moving over time</h3>
          <p className="analytics-surface__subtitle">
            This makes the burst pattern visible so you can see whether the estate is cooling or heating up.
          </p>
        </div>
      </div>
      <table className="report-table analytics-table">
        <thead>
          <tr className="text-left">
            <th className="pb-2 pr-4">Bucket Start</th>
            <th className="pb-2 pr-4">Incident Count</th>
          </tr>
        </thead>
        <tbody>
          {data.map((item) => (
            <tr key={item.bucket_start}>
              <td className="py-2 pr-4">{new Date(item.bucket_start).toLocaleString()}</td>
              <td className="py-2 pr-4">{item.incident_count}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
