import type { ReportQualityCheck } from "../../types/report";

type Props = {
  items: ReportQualityCheck[];
};

export default function ReportQualityChecksCard({ items }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Quality Checks</h2>

      {items.length === 0 ? (
        <div className="text-sm text-gray-500">No quality checks available.</div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.check_code} className="rounded-xl border p-3">
              <div className="font-medium">{item.check_code}</div>
              <div className="mt-1 text-sm text-gray-600">
                Severity {item.severity} · Status {item.status}
              </div>
              <div className="mt-1 text-sm text-gray-700">{item.message}</div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
