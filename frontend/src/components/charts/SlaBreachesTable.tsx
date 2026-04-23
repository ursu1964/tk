import type { SlaBreachItem } from "../../types/analytics";

type Props = {
  data: SlaBreachItem[];
};

export default function SlaBreachesTable({ data }: Props) {
  return (
    <div className="rounded-2xl border p-4">
      <h3 className="mb-4 text-lg font-semibold">SLA Breaches</h3>
      <div className="overflow-auto">
        <table className="min-w-full text-sm">
          <thead>
            <tr className="text-left">
              <th className="pb-2 pr-4">Number</th>
              <th className="pb-2 pr-4">Priority</th>
              <th className="pb-2 pr-4">State</th>
              <th className="pb-2 pr-4">Minutes Past SLA</th>
            </tr>
          </thead>
          <tbody>
            {data.map((item) => (
              <tr key={item.incident_id} className="border-t">
                <td className="py-2 pr-4">{item.number}</td>
                <td className="py-2 pr-4">{item.priority ?? "N/A"}</td>
                <td className="py-2 pr-4">{item.state ?? "N/A"}</td>
                <td className="py-2 pr-4">{item.minutes_past_sla}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
