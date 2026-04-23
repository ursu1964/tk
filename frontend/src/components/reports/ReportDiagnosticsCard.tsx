import type { ReportDiagnostics } from "../../types/report";

type Props = {
  data: ReportDiagnostics | null;
};

export default function ReportDiagnosticsCard({ data }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Diagnostics</h2>

      {!data ? (
        <div className="text-sm text-gray-500">No diagnostics available.</div>
      ) : (
        <>
          <div className="mb-3 text-sm font-medium text-gray-600">Level: {data.level}</div>
          <div className="space-y-2">
            {data.items.map((item) => (
              <div key={item} className="rounded-xl border p-3 text-sm text-gray-700">
                {item}
              </div>
            ))}
          </div>
        </>
      )}
    </section>
  );
}
