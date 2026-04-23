import type { SlaBreachItem } from "../../types/analytics";

type Props = {
  data: SlaBreachItem[];
};

export default function ReportSlaSection({ data }: Props) {
  return (
    <section className="report-section surface-card report-table-shell">
      <h2 className="section-header__title">Current SLA Breaches</h2>
      <table className="report-table">
        <thead>
          <tr className="text-left">
            <th className="pb-2 pr-4">Incident</th>
            <th className="pb-2 pr-4">Priority</th>
            <th className="pb-2 pr-4">State</th>
            <th className="pb-2 pr-4">Minutes Past SLA</th>
          </tr>
        </thead>
        <tbody>
          {data.map((item) => (
            <tr key={item.incident_id}>
              <td className="py-2 pr-4">{item.number}</td>
              <td className="py-2 pr-4">{item.priority ?? "N/A"}</td>
              <td className="py-2 pr-4">{item.state ?? "N/A"}</td>
              <td className="py-2 pr-4">{item.minutes_past_sla}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
