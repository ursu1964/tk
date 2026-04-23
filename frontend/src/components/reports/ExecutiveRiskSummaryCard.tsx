import type { ExecutiveRiskSummary } from "../../types/report";

type Props = {
  data: ExecutiveRiskSummary;
};

export default function ExecutiveRiskSummaryCard({ data }: Props) {
  return (
    <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
      <div className="mb-4 flex items-center justify-between gap-4">
        <h2 className="text-lg font-semibold">Executive Risk Summary</h2>
        <div className="rounded-full border px-3 py-1 text-xs font-medium uppercase tracking-wide">
          {data.overall_risk}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Growth risk</div>
          <div className="mt-1 text-xl font-semibold">{data.growth_risk}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Predicted breaches</div>
          <div className="mt-1 text-xl font-semibold">{data.predicted_breaches}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-sm text-gray-500">Recommended staff</div>
          <div className="mt-1 text-xl font-semibold">{data.recommended_staff}</div>
        </div>
      </div>

      <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2">
        <div className="rounded-xl border p-3">
          <div className="text-xs uppercase tracking-wide text-gray-500">Top hotspot server</div>
          <div className="mt-1 text-sm font-medium">{data.top_hotspot_server ?? "N/A"}</div>
        </div>
        <div className="rounded-xl border p-3">
          <div className="text-xs uppercase tracking-wide text-gray-500">Top hotspot application</div>
          <div className="mt-1 text-sm font-medium">{data.top_hotspot_application ?? "N/A"}</div>
        </div>
      </div>

      <div className="mt-4 rounded-xl border bg-gray-50 p-4 text-sm text-gray-700">
        {data.headline}
      </div>
    </section>
  );
}
