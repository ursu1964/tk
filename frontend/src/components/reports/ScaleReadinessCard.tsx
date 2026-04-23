import type { ScaleReadiness } from "../../types/report";

type Props = {
  data: ScaleReadiness | null;
};

export default function ScaleReadinessCard({ data }: Props) {
  if (!data) {
    return (
      <section className="rounded-2xl border bg-white p-5 shadow-sm">
        <h2 className="mb-4 text-lg font-semibold">Scale Readiness</h2>
        <div className="text-sm text-gray-500">No scale readiness data.</div>
      </section>
    );
  }

  return (
    <section className="rounded-2xl border bg-white p-5 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold">Scale Readiness</h2>
      <div className="mb-3 text-sm font-medium text-gray-600">
        Overall: {data.ready ? "Ready" : "Not ready"}
      </div>
      <div className="space-y-2">
        {data.checks.map((check) => (
          <div key={check} className="rounded-xl border p-3 text-sm text-gray-700">
            {check}
          </div>
        ))}
      </div>
    </section>
  );
}
