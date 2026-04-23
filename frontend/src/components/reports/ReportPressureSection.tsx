import type { IncidentPressureItem } from "../../types/analytics";

type Props = {
  data: IncidentPressureItem[];
};

export default function ReportPressureSection({ data }: Props) {
  return (
    <section className="report-section surface-card report-table-shell analytics-surface">
      <div className="analytics-surface__header">
        <div>
          <div className="analytics-surface__eyebrow">Pressure breakdown</div>
          <h3 className="analytics-surface__title">Where the weight is accumulating</h3>
          <p className="analytics-surface__subtitle">
            Higher weighted pressure means that priority is carrying more operational risk right now.
          </p>
        </div>
      </div>
      <table className="report-table analytics-table">
        <thead>
          <tr className="text-left">
            <th className="pb-2 pr-4">Priority</th>
            <th className="pb-2 pr-4">Active Incidents</th>
            <th className="pb-2 pr-4">Weight</th>
            <th className="pb-2 pr-4">Weighted Pressure</th>
          </tr>
        </thead>
        <tbody>
          {data.map((item) => (
            <tr key={`pressure-${item.priority ?? "none"}`}>
              <td className="py-2 pr-4">{item.priority ?? "N/A"}</td>
              <td className="py-2 pr-4">{item.active_incident_count}</td>
              <td className="py-2 pr-4">{item.weight}</td>
              <td className="py-2 pr-4">{item.weighted_pressure}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
